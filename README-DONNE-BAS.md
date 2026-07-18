# DONNE-BAS v1.0

**DONNE-BAS** est un système de gestion de base de données avancé et puissant écrit en Python.

Créé par **Hidden World - Communauté Tchadienne**.

## Description

DONNE-BAS est un moteur de base de données léger, rapide et sécurisé, inspiré des SGBD modernes. Il permet de créer, gérer et interroger des bases de données sans nécessiter de serveur externe. Toutes les données sont stockées dans des fichiers JSON chiffrables et compressibles.

## Fonctionnalités

- Création et suppression de bases de données
- Création de tables avec types de colonnes
- Insertion, mise à jour, suppression de lignes
- Requêtes SELECT avec filtres WHERE
- Tri ORDER BY
- Pagination LIMIT/OFFSET
- Jointures simples entre tables
- Indexation automatique
- Sauvegarde et restauration
- Chiffrement AES-256 des bases de données
- Compression des fichiers de données
- Mode SQL simplifié
- Logs des opérations
- Export CSV/JSON

## Installation

```bash
pip install -r requirements-donne-bas.txt
```

## Utilisation

Lancez simplement :

```bash
python3 DONNE-BAS.py
```

### Menu principal

| Option | Description |
|--------|-------------|
| 1 | Créer une base de données |
| 2 | Lister les bases de données |
| 3 | Ouvrir une base de données |
| 4 | Supprimer une base de données |
| 5 | Sauvegarder une base de données |
| 6 | Restaurer une base de données |
| 7 | Chiffrer une base de données |
| 8 | Déchiffrer une base de données |
| 9 | Mode SQL interactif |
| 0 | Quitter |

### Exemple d'utilisation

```
[?] Choix : 1
[?] Nom de la base : entreprise
[+] Base 'entreprise' créée.

[?] Choix : 3
[?] Base à ouvrir : entreprise

--- Menu Table ---
[1] Créer une table
[2] Lister les tables
[3] Insérer des données
[4] Afficher les données
[5] Rechercher (WHERE)
[6] Mettre à jour
[7] Supprimer
[8] Supprimer une table
[9] Exporter en CSV
[0] Retour
```

## Commandes SQL supportées

- `CREATE DATABASE nom`
- `USE nom`
- `CREATE TABLE nom (col1 type, col2 type, ...)`
- `INSERT INTO nom VALUES (...)`
- `SELECT * FROM nom`
- `SELECT * FROM nom WHERE col = valeur`
- `SELECT * FROM nom ORDER BY col ASC/DESC`
- `SELECT * FROM nom LIMIT n OFFSET m`
- `UPDATE nom SET col = valeur WHERE col = valeur`
- `DELETE FROM nom WHERE col = valeur`
- `DROP TABLE nom`
- `SHOW DATABASES`
- `SHOW TABLES`

## Types de données

- `INT` : entier
- `FLOAT` : nombre décimal
- `TEXT` : chaîne de caractères
- `BOOL` : booléen
- `DATE` : date
- `EMAIL` : email avec validation

## Dossiers utilisés

- `~/DONNE-BAS/databases/` : bases de données
- `~/DONNE-BAS/backups/` : sauvegardes
- `~/DONNE-BAS/logs/` : logs des opérations

## Avertissement

DONNE-BAS est un projet éducatif. Pour des applications en production nécessitant de hautes performances, privilégiez des SGBD établis comme PostgreSQL, MySQL ou SQLite.

## Auteur

**Hidden World - Communauté Tchadienne**

## Licence

Open source - Éducatif
