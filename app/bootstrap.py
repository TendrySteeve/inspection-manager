"""Bootstrap de l'application : initialisation et composition des dépendances."""

import sys
import logging
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from app.config.settings import settings
from app.infrastructure.database.session import init_database, get_db_manager
from app.infrastructure.logging import setup_logging
from app.application.services import AuthService
from app.presentation.windows import InitAdminWindow, LoginWindow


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


def run_auth_flow(app: QApplication) -> int:
    """
    Exécute le flux d'authentification complet.

    Returns:
        Code de sortie : 0 = succès, 1 = annulé/quitté
    """
    logger = logging.getLogger(__name__)

    # Création du service d'authentification (singleton pour la session)
    auth_service = AuthService()

    # 1. Vérifier si initialisation admin requise
    if auth_service.requires_initialization():
        logger.info("Première installation détectée - affichage écran d'initialisation")
        init_window = InitAdminWindow(auth_service)
        result = init_window.exec()

        if result != InitAdminWindow.DialogCode.Accepted:
            # L'utilisateur a annulé ou fermé la fenêtre
            logger.info("Initialisation annulée par l'utilisateur")
            return 1

        logger.info("Initialisation administrateur terminée avec succès")

    # 2. Afficher l'écran de connexion
    logger.info("Affichage de l'écran de connexion")
    login_window = LoginWindow(auth_service)
    result = login_window.exec()

    if result != LoginWindow.DialogCode.Accepted:
        # L'utilisateur a annulé ou quitté
        logger.info("Connexion annulée ou quittée par l'utilisateur")
        return 1

    logger.info(
        "Connexion réussie",
        extra={
            "user_id": auth_service.current_user.id if auth_service.current_user else None,
            "username": auth_service.current_user.username if auth_service.current_user else None,
        }
    )

    # 3. TODO: Afficher la fenêtre principale (Sprint 03+)
    # main_window = create_main_window(auth_service)
    # if main_window is not None:
    #     main_window.show()
    #     return app.exec()

    # Pour l'instant, on indique que l'authentification a réussi
    # et on quitte (la fenêtre principale n'est pas encore implémentée)
    logger.info("Authentification complète - fenêtre principale non encore implémentée")
    print(f"\n{settings.app_name} v{settings.app_version}")
    print("✅ Authentification réussie")
    print(f"👤 Connecté en tant que : {auth_service.current_user.username}")
    print("ℹ️  Fenêtre principale à implémenter (prochains sprints)")

    return 0


def run_application() -> int:
    """
    Point d'entrée principal de l'application.

    Returns:
        Code de sortie de l'application (0 = succès).
    """
    app = setup_application()
    initialize_infrastructure()

    return run_auth_flow(app)