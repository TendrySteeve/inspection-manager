"""Gestion centralisée des chemins de l'application."""

from pathlib import Path
import sys


def get_base_dir() -> Path:
    """
    Retourne le répertoire de base de l'application.

    En mode développement : racine du projet (parent de app/)
    En mode PyInstaller : dossier temporaire d'extraction (_MEIPASS)
    """
    if getattr(sys, 'frozen', False):
        # Exécutable PyInstaller
        return Path(sys._MEIPASS)
    # Développement : /home/titans/Projet/Inspection-manager
    return Path(__file__).resolve().parents[2]


def get_resources_dir() -> Path:
    """Retourne le répertoire des ressources (icônes, images, etc.)."""
    return get_base_dir() / 'app' / 'presentation' / 'resources'


def get_database_dir() -> Path:
    """Retourne le répertoire de la base de données (données utilisateur)."""
    # Délégation à settings pour la logique OS-spécifique
    from app.config.settings import settings
    return settings.data_dir


def get_database_path() -> Path:
    """Retourne le chemin complet du fichier SQLite."""
    from app.config.settings import settings
    return settings.database_path
