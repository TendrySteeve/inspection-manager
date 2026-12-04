"""Configuration de l'application Inspection Manager."""

from pathlib import Path
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Paramètres globaux de l'application."""

    # Nom de l'application
    app_name: str = "Inspection Manager"
    app_version: str = "0.1.0"

    # Chemins
    @property
    def base_dir(self) -> Path:
        """Répertoire de base de l'application (source ou executable)."""
        # En mode développement : racine du projet
        # En mode PyInstaller : dossier temporaire d'extraction (_MEIPASS)
        if getattr(__import__('sys'), 'frozen', False):
            return Path(__import__('sys')._MEIPASS)
        return Path(__file__).resolve().parents[3]

    @property
    def data_dir(self) -> Path:
        """Répertoire des données utilisateur (persistant)."""
        # Linux : ~/.local/share/InspectionManager
        # Windows : %APPDATA%/InspectionManager
        if os.name == 'nt':
            base = Path(os.environ.get('APPDATA', Path.home() / 'AppData' / 'Roaming'))
        else:
            base = Path.home() / '.local' / 'share'
        path = base / 'InspectionManager'
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def database_path(self) -> Path:
        """Chemin du fichier SQLite."""
        return self.data_dir / 'inspection_manager.db'

    @property
    def database_url(self) -> str:
        """URL de connexion SQLAlchemy pour SQLite."""
        return f"sqlite:///{self.database_path}"

    # Interface
    window_width: int = 1200
    window_height: int = 800
    window_min_width: int = 1000
    window_min_height: int = 700


# Instance globale des paramètres
settings = Settings()
