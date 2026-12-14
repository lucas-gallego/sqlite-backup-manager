import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from backup import snapshot


class TestBackup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "demo #1.db"
        self.folder = self.source.parent / "copies"
        db = sqlite3.connect(self.source)
        self.addCleanup(db.close)
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE sample AS SELECT 42 AS value")
        db.commit()

    def test_live(self):
        with closing(sqlite3.connect(snapshot(self.source, self.folder))) as copy:
            self.assertEqual(copy.execute("SELECT value FROM sample").fetchone(), (42,))

    def test_retention(self):
        old = snapshot(self.source, self.folder)
        other = self.folder / "notes.txt"
        other.touch()
        new = snapshot(self.source, self.folder, 1)
        self.assertTrue(new.exists() and other.exists())
        self.assertFalse(old.exists())

    def test_bad_source(self):
        old = snapshot(self.source, self.folder)
        bad = self.source.with_name("bad.db")
        bad.write_bytes(b"invalid" * 100)
        with self.assertRaises(ValueError):
            snapshot(bad, self.folder, 1)
        with self.assertRaises(sqlite3.DatabaseError):
            snapshot(bad, self.folder.parent / "second")
        self.assertTrue(old.exists())

    def test_invalid_quota(self):
        with self.assertRaises(ValueError):
            snapshot(self.source, self.folder, 0)
