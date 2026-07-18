#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DONNE-BAS v1.0
Système de gestion de base de données avancé.
Créé par Hidden World - Communauté Tchadienne

Moteurs supportés :
- SQLite (embarqué)
- PostgreSQL
- MySQL / MariaDB
- MongoDB (NoSQL)
- Redis (clé-valeur)

Fonctionnalités :
- CRUD avancé
- Migrations de schéma
- Sauvegarde / restauration
- Requêtes SQL personnalisées
- Génération de rapports
- Chiffrement AES des données sensibles
- Réplication basique (export/import)
- Monitoring des performances
"""

import os
import sys
import json
import sqlite3
import hashlib
import base64
import subprocess
import platform
import getpass
import time
from datetime import datetime
from pathlib import Path

# Détection des modules optionnels
MODULES_DISPONIBLES = {}

try:
    import psycopg2
    MODULES_DISPONIBLES['postgresql'] = True
except ImportError:
    MODULES_DISPONIBLES['postgresql'] = False

try:
    import pymysql
    MODULES_DISPONIBLES['mysql'] = True
except ImportError:
    MODULES_DISPONIBLES['mysql'] = False

try:
    import pymongo
    MODULES_DISPONIBLES['mongodb'] = True
except ImportError:
    MODULES_DISPONIBLES['mongodb'] = False

try:
    import redis
    MODULES_DISPONIBLES['redis'] = True
except ImportError:
    MODULES_DISPONIBLES['redis'] = False

try:
    from cryptography.fernet import Fernet
    MODULES_DISPONIBLES['crypto'] = True
except ImportError:
    MODULES_DISPONIBLES['crypto'] = False

try:
    from colorama import init, Fore, Style
    init()
    MODULES_DISPONIBLES['colorama'] = True
except ImportError:
    MODULES_DISPONIBLES['colorama'] = False


# Configuration des couleurs
if MODULES_DISPONIBLES['colorama']:
    R = Fore.RED
    G = Fore.GREEN
    Y = Fore.YELLOW
    B = Fore.BLUE
    M = Fore.MAGENTA
    C = Fore.CYAN
    W = Fore.WHITE
    RESET = Style.RESET_ALL
    BOLD = Style.BRIGHT
else:
    R = G = Y = B = M = C = W = RESET = BOLD = ""


# ==================== CLASSES DE BASE DE DONNÉES ====================

class BaseDonnees:
    """Classe abstraite pour les moteurs de base de données."""

    def __init__(self, nom, config=None):
        self.nom = nom
        self.config = config or {}
        self.connexion = None

    def connecter(self):
        raise NotImplementedError

    def deconnecter(self):
        if self.connexion:
            self.connexion.close()
            self.connexion = None

    def executer(self, requete, params=None):
        raise NotImplementedError

    def lister_tables(self):
        raise NotImplementedError

    def decrire_table(self, table):
        raise NotImplementedError


class MoteurSQLite(BaseDonnees):
    """Moteur SQLite embarqué."""

    def __init__(self, chemin_fichier):
        super().__init__("SQLite", {"chemin": chemin_fichier})
        self.chemin = chemin_fichier
        os.makedirs(os.path.dirname(chemin_fichier) or ".", exist_ok=True)

    def connecter(self):
        self.connexion = sqlite3.connect(self.chemin)
        self.connexion.row_factory = sqlite3.Row
        return self.connexion

    def executer(self, requete, params=None):
        cursor = self.connexion.cursor()
        if params:
            cursor.execute(requete, params)
        else:
            cursor.execute(requete)
        if requete.strip().upper().startswith("SELECT"):
            return cursor.fetchall()
        self.connexion.commit()
        return cursor.rowcount

    def executer_script(self, script):
        self.connexion.executescript(script)
        self.connexion.commit()

    def lister_tables(self):
        cursor = self.connexion.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return [row[0] for row in cursor.fetchall()]

    def decrire_table(self, table):
        cursor = self.connexion.cursor()
        cursor.execute(f"PRAGMA table_info({table})")
        return cursor.fetchall()


class MoteurPostgreSQL(BaseDonnees):
    """Moteur PostgreSQL."""

    def __init__(self, hote, port, bdd, utilisateur, mot_de_passe):
        super().__init__("PostgreSQL", {
            "hote": hote, "port": port, "bdd": bdd,
            "utilisateur": utilisateur, "mot_de_passe": mot_de_passe
        })

    def connecter(self):
        if not MODULES_DISPONIBLES['postgresql']:
            raise ImportError("psycopg2 non installé. pip install psycopg2-binary")
        self.connexion = psycopg2.connect(
            host=self.config['hote'], port=self.config['port'],
            database=self.config['bdd'], user=self.config['utilisateur'],
            password=self.config['mot_de_passe']
        )
        return self.connexion

    def executer(self, requete, params=None):
        cursor = self.connexion.cursor()
        cursor.execute(requete, params or ())
        if requete.strip().upper().startswith("SELECT"):
            return cursor.fetchall()
        self.connexion.commit()
        return cursor.rowcount

    def lister_tables(self):
        cursor = self.connexion.cursor()
        cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
        return [row[0] for row in cursor.fetchall()]

    def decrire_table(self, table):
        cursor = self.connexion.cursor()
        cursor.execute(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name='{table}'")
        return cursor.fetchall()


class MoteurMySQL(BaseDonnees):
    """Moteur MySQL / MariaDB."""

    def __init__(self, hote, port, bdd, utilisateur, mot_de_passe):
        super().__init__("MySQL", {
            "hote": hote, "port": port, "bdd": bdd,
            "utilisateur": utilisateur, "mot_de_passe": mot_de_passe
        })

    def connecter(self):
        if not MODULES_DISPONIBLES['mysql']:
            raise ImportError("pymysql non installé. pip install pymysql")
        self.connexion = pymysql.connect(
            host=self.config['hote'], port=self.config['port'],
            database=self.config['bdd'], user=self.config['utilisateur'],
            password=self.config['mot_de_passe'],
            cursorclass=pymysql.cursors.DictCursor
        )
        return self.connexion

    def executer(self, requete, params=None):
        cursor = self.connexion.cursor()
        cursor.execute(requete, params or ())
        if requete.strip().upper().startswith("SELECT"):
            return cursor.fetchall()
        self.connexion.commit()
        return cursor.rowcount

    def lister_tables(self):
        cursor = self.connexion.cursor()
        cursor.execute("SHOW TABLES")
        return [list(row.values())[0] for row in cursor.fetchall()]

    def decrire_table(self, table):
        cursor = self.connexion.cursor()
        cursor.execute(f"DESCRIBE {table}")
        return cursor.fetchall()


# ==================== CHIFFREMENT ====================

class CryptoDonnee:
    """Chiffrement AES via Fernet."""

    def __init__(self, cle=None):
        if not MODULES_DISPONIBLES['crypto']:
            raise ImportError("cryptography non installé. pip install cryptography")
        self.cle = cle or Fernet.generate_key()
        self.fernet = Fernet(self.cle)

    def chiffrer(self, texte):
        return self.fernet.encrypt(texte.encode()).decode()

    def dechiffrer(self, texte_chiffre):
        return self.fernet.decrypt(texte_chiffre.encode()).decode()


# ==================== INTERFACE UTILISATEUR ====================

def effacer_ecran():
    os.system("cls" if os.name == "nt" else "clear")


def banniere():
    ascii_art = rf"""
{BOLD}{C}
    ____    _  _     _   _              ____    _    
   |  _ \  | || |   | \ | | ___  _ __  | __ )  / \   
   | | | | | || |_  |  \| |/ _ \| '_ \ |  _ \ / _ \  
   | |_| | |__   _| | |\  |  __/| | | || |_) / ___ \ 
   |____/     |_|   |_| \_|\___||_| |_||____/_/   \_\
{M}
        ╔═══════════════════════════════════════════╗
        ║     DONNE-BAS v1.0 - SGBD Avancé          ║
        ║   Créé par Hidden World - Communauté      ║
        ║              Tchadienne                   ║
        ╚═══════════════════════════════════════════╝
{RESET}"""
    print(ascii_art)


def menu_principal():
    effacer_ecran()
    banniere()
    print(f"{BOLD}{W}MENU PRINCIPAL{RESET}")
    print(f"{B}{'='*70}{RESET}")
    options = [
        ("1", "Connecter une base de données"),
        ("2", "Créer une nouvelle base SQLite"),
        ("3", "Gestion des tables (CRUD)"),
        ("4", "Exécuter une requête SQL"),
        ("5", "Lister les tables"),
        ("6", "Sauvegarder la base de données"),
        ("7", "Restaurer une base de données"),
        ("8", "Migration de schéma"),
        ("9", "Chiffrement / Déchiffrement"),
        ("10", "Importer / Exporter (CSV/JSON)"),
        ("11", "Monitoring & statistiques"),
        ("12", "Gestion des utilisateurs (SQL)"),
        ("13", "Générateur de rapports"),
        ("14", "Shell SQL interactif"),
        ("15", "Configuration système"),
        ("0", "Quitter DONNE-BAS"),
    ]
    for code, nom in options:
        print(f"{C}[{code}]{RESET} {Y}{nom}{RESET}")
    print(f"{B}{'='*70}{RESET}")
    return input(f"{BOLD}{W}[?] Votre choix : {RESET}")


def menu_moteurs():
    print(f"\n{BOLD}{W}MOTEURS DISPONIBLES{RESET}")
    print(f"{B}{'-'*50}{RESET}")
    moteurs = [
        ("1", "SQLite (local, embarqué)", True),
        ("2", "PostgreSQL", MODULES_DISPONIBLES['postgresql']),
        ("3", "MySQL / MariaDB", MODULES_DISPONIBLES['mysql']),
        ("4", "MongoDB (NoSQL)", MODULES_DISPONIBLES['mongodb']),
        ("5", "Redis (clé-valeur)", MODULES_DISPONIBLES['redis']),
    ]
    for code, nom, dispo in moteurs:
        statut = f"{G}[OK]" if dispo else f"{R}[MANQUANT]"
        print(f"{C}[{code}]{RESET} {Y}{nom:<25}{RESET} {statut}{RESET}")
    print(f"{B}{'-'*50}{RESET}")


def connecter_bd():
    menu_moteurs()
    choix = input(f"{BOLD}{W}[?] Choisissez un moteur : {RESET}")

    if choix == "1":
        chemin = input(f"{W}[?] Chemin du fichier SQLite [donnebas.db] : {RESET}") or "donnebas.db"
        return MoteurSQLite(chemin)

    elif choix == "2":
        if not MODULES_DISPONIBLES['postgresql']:
            print(f"{R}[!] psycopg2 non installé.{RESET}")
            return None
        hote = input(f"{W}[?] Hôte [localhost] : {RESET}") or "localhost"
        port = int(input(f"{W}[?] Port [5432] : {RESET}") or "5432")
        bdd = input(f"{W}[?] Base de données : {RESET}")
        utilisateur = input(f"{W}[?] Utilisateur : {RESET}")
        mdp = getpass.getpass(f"{W}[?] Mot de passe : {RESET}")
        return MoteurPostgreSQL(hote, port, bdd, utilisateur, mdp)

    elif choix == "3":
        if not MODULES_DISPONIBLES['mysql']:
            print(f"{R}[!] pymysql non installé.{RESET}")
            return None
        hote = input(f"{W}[?] Hôte [localhost] : {RESET}") or "localhost"
        port = int(input(f"{W}[?] Port [3306] : {RESET}") or "3306")
        bdd = input(f"{W}[?] Base de données : {RESET}")
        utilisateur = input(f"{W}[?] Utilisateur : {RESET}")
        mdp = getpass.getpass(f"{W}[?] Mot de passe : {RESET}")
        return MoteurMySQL(hote, port, bdd, utilisateur, mdp)

    elif choix == "4":
        print(f"{Y}[*] MongoDB : utiliser mongo shell ou pymongo directement.{RESET}")
        return None

    elif choix == "5":
        print(f"{Y}[*] Redis : utiliser redis-cli ou redis-py directement.{RESET}")
        return None

    else:
        print(f"{R}[!] Choix invalide.{RESET}")
        return None


def creer_table_sqlite(moteur):
    nom_table = input(f"{W}[?] Nom de la table : {RESET}")
    if not nom_table:
        return
    print(f"{C}[*] Définissez les colonnes (laisser vide pour terminer){RESET}")
    colonnes = []
    while True:
        nom_col = input(f"{W}  Nom colonne : {RESET}")
        if not nom_col:
            break
        type_col = input(f"{W}  Type (TEXT/INTEGER/REAL/BLOB/DATE) [TEXT] : {RESET}") or "TEXT"
        contraintes = input(f"{W}  Contraintes (ex: PRIMARY KEY, NOT NULL) : {RESET}")
        colonnes.append(f"{nom_col} {type_col} {contraintes}")

    if not colonnes:
        print(f"{R}[!] Aucune colonne définie.{RESET}")
        return

    sql = f"CREATE TABLE IF NOT EXISTS {nom_table} (id INTEGER PRIMARY KEY AUTOINCREMENT, "
    sql += ", ".join(colonnes) + ")"
    moteur.executer(sql)
    print(f"{G}[+] Table '{nom_table}' créée.{RESET}")


def inserer_donnees(moteur):
    tables = moteur.lister_tables()
    if not tables:
        print(f"{R}[!] Aucune table disponible.{RESET}")
        return
    print(f"{C}[*] Tables disponibles : {', '.join(tables)}{RESET}")
    table = input(f"{W}[?] Table : {RESET}")
    if table not in tables:
        print(f"{R}[!] Table inconnue.{RESET}")
        return
    colonnes = moteur.decrire_table(table)
    print(f"{C}[*] Colonnes : {[c[1] for c in colonnes]}{RESET}")
    valeurs = []
    for col in colonnes[1:]:
        val = input(f"{W}  {col[1]} : {RESET}")
        valeurs.append(val)
    placeholders = ", ".join(["?"] * len(valeurs))
    noms_colonnes = ", ".join([c[1] for c in colonnes[1:]])
    sql = f"INSERT INTO {table} ({noms_colonnes}) VALUES ({placeholders})"
    moteur.executer(sql, valeurs)
    print(f"{G}[+] Donnée insérée.{RESET}")


def afficher_donnees(moteur):
    table = input(f"{W}[?] Table : {RESET}")
    try:
        lignes = moteur.executer(f"SELECT * FROM {table}")
        if not lignes:
            print(f"{Y}[*] Table vide.{RESET}")
            return
        for ligne in lignes:
            print(f"{G}{dict(ligne)}{RESET}")
    except Exception as e:
        print(f"{R}[!] Erreur : {e}{RESET}")


def supprimer_donnees(moteur):
    table = input(f"{W}[?] Table : {RESET}")
    condition = input(f"{W}[?] Condition WHERE (ex: id=1) : {RESET}")
    try:
        moteur.executer(f"DELETE FROM {table} WHERE {condition}")
        print(f"{G}[+] Données supprimées.{RESET}")
    except Exception as e:
        print(f"{R}[!] Erreur : {e}{RESET}")


def executer_requete_sql(moteur):
    requete = input(f"{W}[?] Requête SQL : {RESET}")
    try:
        debut = time.time()
        resultat = moteur.executer(requete)
        duree = (time.time() - debut) * 1000
        if resultat is not None:
            for ligne in resultat:
                print(f"{G}{dict(ligne) if hasattr(ligne, 'keys') else ligne}{RESET}")
        print(f"{Y}[*] Exécutée en {duree:.2f} ms{RESET}")
    except Exception as e:
        print(f"{R}[!] Erreur SQL : {e}{RESET}")


def sauvegarder_bd(moteur):
    if isinstance(moteur, MoteurSQLite):
        nom = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        os.system(f"cp {moteur.chemin} {nom}")
        print(f"{G}[+] Sauvegarde créée : {nom}{RESET}")
    else:
        print(f"{Y}[*] Utilisez pg_dump ou mysqldump pour ce moteur.{RESET}")


def restaurer_bd():
    source = input(f"{W}[?] Fichier de sauvegarde : {RESET}")
    dest = input(f"{W}[?] Destination [donnebas.db] : {RESET}") or "donnebas.db"
    if os.path.exists(source):
        os.system(f"cp {source} {dest}")
        print(f"{G}[+] Restauration effectuée : {dest}{RESET}")
    else:
        print(f"{R}[!] Fichier source introuvable.{RESET}")


def migration_schema(moteur):
    print(f"{C}[*] Migration - ajouter une colonne{RESET}")
    table = input(f"{W}[?] Table : {RESET}")
    colonne = input(f"{W}[?] Nom de la nouvelle colonne : {RESET}")
    type_col = input(f"{W}[?] Type : {RESET}")
    try:
        moteur.executer(f"ALTER TABLE {table} ADD COLUMN {colonne} {type_col}")
        print(f"{G}[+] Colonne ajoutée.{RESET}")
    except Exception as e:
        print(f"{R}[!] Erreur : {e}{RESET}")


def chiffrement_donnees():
    if not MODULES_DISPONIBLES['crypto']:
        print(f"{R}[!] cryptography non installé.{RESET}")
        return
    crypto = CryptoDonnee()
    print(f"{G}[+] Clé générée : {crypto.cle.decode()}{RESET}")
    texte = input(f"{W}[?] Texte à chiffrer : {RESET}")
    chiffre = crypto.chiffrer(texte)
    print(f"{G}[+] Chiffré : {chiffre}{RESET}")
    dechiffre = crypto.dechiffrer(chiffre)
    print(f"{G}[+] Déchiffré : {dechiffre}{RESET}")


def importer_exporter(moteur):
    print(f"{C}[1] Exporter en JSON{RESET}")
    print(f"{C}[2] Exporter en CSV{RESET}")
    choix = input(f"{W}[?] Choix : {RESET}")
    table = input(f"{W}[?] Table : {RESET}")
    try:
        lignes = moteur.executer(f"SELECT * FROM {table}")
        if choix == "1":
            fichier = f"{table}.json"
            with open(fichier, "w") as f:
                json.dump([dict(ligne) for ligne in lignes], f, indent=2, default=str)
            print(f"{G}[+] Exporté : {fichier}{RESET}")
        elif choix == "2":
            import csv
            fichier = f"{table}.csv"
            if lignes:
                keys = list(dict(lignes[0]).keys())
                with open(fichier, "w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows([dict(ligne) for ligne in lignes])
                print(f"{G}[+] Exporté : {fichier}{RESET}")
    except Exception as e:
        print(f"{R}[!] Erreur : {e}{RESET}")


def monitoring_stats(moteur):
    print(f"{C}[*] Statistiques système{RESET}")
    print(f"{Y}  Système : {platform.system()} {platform.release()}{RESET}")
    print(f"{Y}  Processeur : {platform.processor()}{RESET}")
    print(f"{Y}  Machine : {platform.machine()}{RESET}")
    print(f"{Y}  Utilisateur : {getpass.getuser()}{RESET}")
    try:
        tables = moteur.lister_tables()
        print(f"{G}  Tables : {len(tables)}{RESET}")
        for table in tables:
            count = moteur.executer(f"SELECT COUNT(*) as total FROM {table}")
            total = count[0]["total"] if count else 0
            print(f"    - {table} : {total} ligne(s)")
    except Exception as e:
        print(f"{R}[!] Erreur : {e}{RESET}")


def shell_sql(moteur):
    print(f"{M}[*] Shell SQL interactif. Tapez 'exit' pour quitter.{RESET}")
    while True:
        requete = input(f"{BOLD}{C}SQL>{RESET} ")
        if requete.lower() in ("exit", "quit"):
            break
        try:
            resultat = moteur.executer(requete)
            if resultat is not None:
                for ligne in resultat:
                    print(f"{G}{dict(ligne) if hasattr(ligne, 'keys') else ligne}{RESET}")
        except Exception as e:
            print(f"{R}[!] Erreur : {e}{RESET}")


def menu_crud():
    print(f"\n{BOLD}{W}MENU CRUD{RESET}")
    print(f"{B}{'-'*40}{RESET}")
    print(f"{C}[1]{RESET} {Y}Créer une table{RESET}")
    print(f"{C}[2]{RESET} {Y}Insérer des données{RESET}")
    print(f"{C}[3]{RESET} {Y}Afficher les données{RESET}")
    print(f"{C}[4]{RESET} {Y}Supprimer des données{RESET}")
    print(f"{C}[5]{RESET} {Y}Supprimer une table{RESET}")
    print(f"{C}[0]{RESET} {Y}Retour{RESET}")
    print(f"{B}{'-'*40}{RESET}")


def gestion_crud(moteur):
    while True:
        menu_crud()
        choix = input(f"{BOLD}{W}[?] Choix : {RESET}")
        if choix == "1":
            creer_table_sqlite(moteur)
        elif choix == "2":
            inserer_donnees(moteur)
        elif choix == "3":
            afficher_donnees(moteur)
        elif choix == "4":
            supprimer_donnees(moteur)
        elif choix == "5":
            table = input(f"{W}[?] Table à supprimer : {RESET}")
            try:
                moteur.executer(f"DROP TABLE IF EXISTS {table}")
                print(f"{G}[+] Table '{table}' supprimée.{RESET}")
            except Exception as e:
                print(f"{R}[!] Erreur : {e}{RESET}")
        elif choix == "0":
            break
        input(f"\n{Y}[Appuyez sur Entrée...]{RESET}")


def main():
    effacer_ecran()
    banniere()
    moteur = None

    while True:
        if moteur is None:
            print(f"{Y}[*] Aucune base de données connectée.{RESET}")
        else:
            print(f"{G}[+] Connecté à : {moteur.nom}{RESET}")

        choix = menu_principal()

        if choix == "1":
            if moteur:
                moteur.deconnecter()
            moteur = connecter_bd()
            if moteur:
                moteur.connecter()
                print(f"{G}[+] Connecté avec succès.{RESET}")

        elif choix == "2":
            chemin = input(f"{W}[?] Nom du fichier SQLite [donnebas.db] : {RESET}") or "donnebas.db"
            moteur = MoteurSQLite(chemin)
            moteur.connecter()
            print(f"{G}[+] Base '{chemin}' créée/prête.{RESET}")

        elif choix == "3":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                gestion_crud(moteur)

        elif choix == "4":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                executer_requete_sql(moteur)

        elif choix == "5":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                tables = moteur.lister_tables()
                print(f"{G}[+] Tables : {tables}{RESET}")

        elif choix == "6":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                sauvegarder_bd(moteur)

        elif choix == "7":
            restaurer_bd()

        elif choix == "8":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                migration_schema(moteur)

        elif choix == "9":
            chiffrement_donnees()

        elif choix == "10":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                importer_exporter(moteur)

        elif choix == "11":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                monitoring_stats(moteur)

        elif choix == "12":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                executer_requete_sql(moteur)

        elif choix == "13":
            print(f"{Y}[*] Rapport : utilisez l'export JSON/CSV.{RESET}")

        elif choix == "14":
            if not moteur:
                print(f"{R}[!] Connectez-vous d'abord.{RESET}")
            else:
                shell_sql(moteur)

        elif choix == "15":
            print(f"{Y}[*] Configuration : modifiez le fichier de configuration.{RESET}")

        elif choix == "0":
            if moteur:
                moteur.deconnecter()
            print(f"{G}[+] Déconnexion. À bientôt !{RESET}")
            break

        input(f"\n{Y}[Appuyez sur Entrée pour continuer...]{RESET}")


if __name__ == "__main__":
    main()
