#!/usr/bin/env python3
"""
Script de sauvegarde de la base de données Inspection Manager.

Usage:
    python scripts/backup_db.py [--output-dir DIR] [--name NAME]

Sauvegarde le fichier SQLite vers un répertoire spécifié avec horodatage.
"""

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

# Ajouter le répertoire racine au path pour importer les settings
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config.settings import settings


def backup_database(output_dir: Path = None, name: str = None) -> Path:
    """
    Sauvegarde la base de données SQLite.

    Args:
        output_dir: Répertoire de destination (défaut: data_dir/backups)
        name: Nom de base pour le fichier (défaut: inspection_manager_YYYYMMDD_HHMMSS)

    Returns:
        Chemin du fichier de sauvegarde créé.
    """
    db_path = settings.database_path

    if not db_path.exists():
        raise FileNotFoundError(f"Base de données introuvable : {db_path}")

    # Répertoire de sauvegarde par défaut
    if output_dir is None:
        output_dir = settings.data_dir / 'backups'

    output_dir.mkdir(parents=True, exist_ok=True)

    # Nom du fichier avec horodatage
    if name is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name = f"inspection_manager_{timestamp}"

    # Assurer l'extension .db
    if not name.endswith('.db'):
        name += '.db'

    backup_path = output_dir / name

    # Copier le fichier
    shutil.copy2(db_path, backup_path)

    print(f"✅ Sauvegarde créée : {backup_path}")
    print(f"   Taille : {backup_path.stat().st_size} octets")

    return backup_path


def restore_database(backup_path: Path) -> None:
    """
    Restaure la base de données depuis une sauvegarde.

    Args:
        backup_path: Chemin vers le fichier de sauvegarde (.db)
    """
    db_path = settings.database_path

    if not backup_path.exists():
        raise FileNotFoundError(f"Fichier de sauvegarde introuvable : {backup_path}")

    if not backup_path.suffix == '.db':
        raise ValueError("Le fichier de sauvegarde doit avoir l'extension .db")

    # Sauvegarder l'actuelle avant restauration (au cas où)
    if db_path.exists():
        emergency_backup = settings.data_dir / f"emergency_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        shutil.copy2(db_path, emergency_backup)
        print(f"⚠️  Sauvegarde d'urgence de la base actuelle : {emergency_backup}")

    # Restaurer
    shutil.copy2(backup_path, db_path)
    print(f"✅ Base de données restaurée depuis : {backup_path}")


def list_backups() -> list:
    """Liste les sauvegardes disponibles."""
    backup_dir = settings.data_dir / 'backups'
    if not backup_dir.exists():
        return []

    backups = sorted(backup_dir.glob("*.db"), key=lambda p: p.stat().st_mtime, reverse=True)
    return backups


def main():
    parser = argparse.ArgumentParser(description="Sauvegarde/restauration de la base Inspection Manager")
    subparsers = parser.add_subparsers(dest='command', required=True)

    # Commande backup
    backup_parser = subparsers.add_parser('backup', help='Créer une sauvegarde')
    backup_parser.add_argument('--output-dir', '-o', type=Path, help='Répertoire de destination')
    backup_parser.add_argument('--name', '-n', type=str, help='Nom du fichier (sans extension)')

    # Commande restore
    restore_parser = subparsers.add_parser('restore', help='Restaurer une sauvegarde')
    restore_parser.add_argument('backup_file', type=Path, help='Fichier de sauvegarde à restaurer')

    # Commande list
    list_parser = subparsers.add_parser('list', help='Lister les sauvegardes')

    args = parser.parse_args()

    try:
        if args.command == 'backup':
            backup_database(args.output_dir, args.name)
        elif args.command == 'restore':
            restore_database(args.backup_file)
        elif args.command == 'list':
            backups = list_backups()
            if not backups:
                print("Aucune sauvegarde trouvée.")
            else:
                print(f"Sauvegardes dans {settings.data_dir / 'backups'} :")
                for b in backups:
                    mtime = datetime.fromtimestamp(b.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                    size = b.stat().st_size
                    print(f"  {b.name}  ({size} octets, {mtime})")
    except Exception as e:
        print(f"❌ Erreur : {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()