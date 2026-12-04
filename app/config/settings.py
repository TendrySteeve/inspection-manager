"""Configuration de l'application Inspection Manager."""

from pathlib import Path
from dataclasses import dataclass

from app.infrastructure.paths import (
    get_base_path,
    get_user_data_dir,
    get_user_database_path,
    get_resource_path,
)


@dataclass(frozen=True)
class Settings:
    """Paramètres globaux de l'application."""

    # Nom de l'application
    app_name: str = "Inspection Manager"
    app_version: str = "0.1.0"

    # Chemins
    @property
    def base_dir(self) -> Path:
        """Répertoire de base de l'application (source ou executable PyInstaller)."""
        return get_base_path()

    @property
    def data_dir(self) -> Path:
        """Répertoire des données utilisateur (persistant, hors package)."""
        return get_user_data_dir()

    @property
    def database_path(self) -> Path:
        """Chemin du fichier SQLite utilisateur (persistant)."""
        return get_user_database_path()

    @property
    def database_url(self) -> str:
        """URL de connexion SQLAlchemy pour SQLite."""
        return f"sqlite:///{self.database_path}"

    def resource_path(self, relative_path: str) -> Path:
        """
        Résout le chemin vers une ressource intégrée (icônes, styles, etc.).

        Fonctionne en mode développement ET en mode PyInstaller (frozen).
        """
        return get_resource_path(relative_path)

    # Interface
    window_width: int = 1200
    window_height: int = 800
    window_min_width: int = 1000
    window_min_height: int = 700


# Instance globale des paramètres
settings = Settings()