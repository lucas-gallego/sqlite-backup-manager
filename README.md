# SQLite Backup Manager

Sauvegarder une base SQLite ouverte avec l’API native de Python. Chaque copie passe par `PRAGMA integrity_check` avant de recevoir son nom définitif. La source est ouverte en lecture seule.

## Démonstration locale

Dans un répertoire neuf, créer une base fictive puis deux copies horodatées en UTC.

```sh
python3 -c "import sqlite3; db=sqlite3.connect('demo.db'); db.execute('CREATE TABLE demo AS SELECT 42 AS value'); db.commit(); db.close()"
python3 backup.py demo.db backups
python3 backup.py demo.db backups --keep 14
```

Sans `--keep`, toutes les copies sont conservées. Avec `--keep 14`, les anciennes copies au format du programme au-delà de 14 sont supprimées après validation de la nouvelle copie. Utiliser un dossier vide dédié par source, en dehors du dépôt pour des données réelles. Le fichier local `.source` conserve le chemin absolu de la base. Ne jamais le publier.

## Restauration

Copier un instantané vers un **nouveau** fichier de travail, vérifier les données et tester l’application sur cette copie avant toute bascule. Les sauvegardes ne sont pas chiffrées. Le contrôle d’intégrité ne remplace pas un test de restauration.

Le système de fichiers de destination doit accepter les liens physiques. Exécuter une seule sauvegarde à la fois par dossier.

## Prérequis et tests

Python 3.10 ou plus récent sur Linux ou macOS. Aucune bibliothèque Python externe à installer. Lancer les tests depuis la racine du projet.

```sh
python3 -m unittest -v
```
