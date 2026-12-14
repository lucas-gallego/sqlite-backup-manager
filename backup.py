"""Create verified SQLite snapshots. Pruning is opt-in."""
import argparse
import os
import re
import sqlite3
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path


def snapshot(source, folder, keep=None):
    if keep is not None and keep < 1:
        raise ValueError("La rétention doit être positive.")
    source = source.resolve(strict=True)
    if not source.is_file() or source.stat().st_size == 0:
        raise ValueError("Base vide ou inaccessible.")
    folder = folder.resolve()
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    if source.is_relative_to(folder):
        raise ValueError("La source doit rester hors du dossier de sauvegarde.")
    marker = folder / ".source"
    if not marker.exists():
        if any(folder.iterdir()):
            raise ValueError("Choisir un nouveau dossier dédié à cette base.")
        with marker.open("x", encoding="utf-8") as file:
            file.write(str(source))
    if marker.read_text(encoding="utf-8") != str(source):
        raise ValueError("Ce dossier appartient à une autre base.")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    dest = folder / f"snapshot-{stamp}.sqlite3"
    fd, name = tempfile.mkstemp(dir=folder)
    os.close(fd)
    temp = Path(name)
    try:
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src:
            with closing(sqlite3.connect(temp)) as target:
                src.backup(target)
                if target.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise ValueError("Copie invalide.")
        os.link(temp, dest)
    finally:
        temp.unlink(missing_ok=True)
    if keep is not None:
        copies = sorted(p for p in folder.iterdir() if p != dest and not p.is_symlink()
                        and p.is_file() and re.fullmatch(r"snapshot-\d{8}-\d{6}-\d{6}\.sqlite3", p.name))
        for old in copies[:max(0, len(copies) - keep + 1)]:
            old.unlink()
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--keep", type=int, help="Supprimer les anciennes copies au-delà de cette limite")
    args = parser.parse_args()
    print(snapshot(args.source, args.folder, args.keep).name)
