"""Bootstrap de l'application : initialisation et composition des dépendances."""

import sys
import logging
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from app.config.settings import settings
from app.infrastructure.database.session import init_database, get_db_manager
from app.infrastructure.logging import setup_logging


def setup_application() -> QApplication:
    """
    Configure et retourne l'instance QApplication.

    Doit être appelée avant toute création de widget Qt.
    """
    # Configuration de l'application Qt
    app = QApplication(sys.argv)
    app.setApplicationName(settings.app_name)
    app.setApplicationVersion(settings.app_version)
    app.setOrganizationName("InspectionManager")
    app.setOrganizationDomain("inspection-manager.local")

    # Gestion des exceptions non capturées dans l'event loop Qt
    sys.excepthook = _handle_exception

    return app


def _handle_exception(exc_type, exc_value, exc_traceback):
    """Gestionnaire global d'exceptions non capturées."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    logger = logging.getLogger(__name__)
    logger.critical(
        "Exception non gérée",
        exc_info=(exc_type, exc_value, exc_traceback)
    )


def initialize_infrastructure() -> None:
    """Initialise l'infrastructure (logs, base de données, chemins)."""
    # 1. Configuration des logs
    setup_logging()

    # 2. Initialisation de la base de données
    init_database()

    logger = logging.getLogger(__name__)
    logger.info(
        "Infrastructure initialisée",
        extra={
            "app_name": settings.app_name,
            "app_version": settings.app_version,
            "database_path": str(settings.database_path),
            "data_dir": str(settings.data_dir),
        }
    )


def create_main_window():
    """
    Crée et retourne la fenêtre principale.

    À implémenter quand les fenêtres seront développées.
    Pour l'instant, retourne None.
    """
    # TODO: Implémenter quand la fenêtre principale sera créée (Sprint 02+)
    # from app.presentation.windows.main_window import MainWindow
    # return MainWindow()
    return None


def run_application() -> int:
    """
    Point d'entrée principal de l'application.

    Returns:
        Code de sortie de l'application (0 = succès).
    """
    app = setup_application()
    initialize_infrastructure()

    window = create_main_window()
    if window is not None:
        window.show()
        return app.exec()
    else:
        # Mode temporaire : affiche un message et quitte
        logger = logging.getLogger(__name__)
        logger.info("Aucune fenêtre principale définie - démarrage en mode test")
        print(f"{settings.app_name} v{settings.app_version}")
        print("Infrastructure initialisée avec succès.")
        print("Base de données :", settings.database_path)
        return 0