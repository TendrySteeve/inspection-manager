"""Résolution centralisée des chemins pour compatibilité PyInstaller / développement."""

import sys
from pathlib import Path


def get_base_path() -> Path:
    """
    Retourne le chemin de base de l'application.

    - En mode développement : racine du projet (parent de app/)
    - En mode PyInstaller (frozen) : dossier temporaire d'extraction (sys._MEIPASS)
    """
    if getattr(sys, 'frozen', False):
        # Mode exécutable PyInstaller
        # sys._MEIPASS contient le chemin du dossier temporaire d'extraction
        return Path(sys._MEIPASS)
    # Mode développement : __file__ = app/infrastructure/paths.py
    # Racine du projet = parents[3] (app/infrastructure/paths.py -> app -> projet)
    return Path(__file__).resolve().parents[3]


def get_resource_path(relative_path: str) -> Path:
    """
    Résout le chemin absolu vers une ressource intégrée à l'application.

    Usage:
        icon_path = get_resource_path("resources/icon.ico")
        style_path = get_resource_path("resources/style.qss")

    Args:
        relative_path: Chemin relatif depuis la racine du projet (mode dev)
                       ou depuis sys._MEIPASS (mode frozen)

    Returns:
        Path absolu vers la ressource
    """
    base = get_base_path()
    return base / relative_path


def get_user_data_dir() -> Path:
    """
    Retourne le répertoire des données utilisateur (persistant, hors package).

    - Linux : ~/.local/share/InspectionManager
    - Windows : %APPDATA%/InspectionManager

    Ce répertoire N'EST PAS dans sys._MEIPASS et persiste entre les mises à jour.
    """
    import os
    if os.name == 'nt':
        base = Path(os.environ.get('APPDATA', Path.home() / 'AppData' / 'Roaming'))
    else:
        base = Path.home() / '.local' / 'share'
    path = base / 'InspectionManager'
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_user_database_path() -> Path:
    """Chemin du fichier SQLite utilisateur (persistant)."""
    return get_user_data_dir() / 'inspection_manager.db'


def get_user_logs_dir() -> Path:
    """Répertoire des logs utilisateur (persistant)."""
    path = get_user_data_dir() / 'logs'
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_user_backups_dir() -> Path:
    """Répertoire des sauvegardes utilisateur (persistant)."""
    path = get_user_data_dir() / 'backups'
    path.mkdir(parents=True, exist_ok=True)
    return path