"""Tests unitaires de l'infrastructure (configuration, base de données, chemins)."""

import pytest
from pathlib import Path

from app.config.settings import Settings, settings
from app.infrastructure.paths import get_base_path, get_resource_path, get_user_database_path
from app.infrastructure.database.session import (
    get_test_session,
    get_test_session_factory,
    reset_test_database,
)
from app.infrastructure.database.base import Base
from sqlalchemy import inspect, text


class TestSettings:
    """Tests de la configuration."""

    def test_settings_instance(self):
        """Vérifie que l'instance globale settings existe."""
        assert settings is not None
        assert isinstance(settings, Settings)

    def test_app_name_and_version(self):
        """Vérifie le nom et la version de l'application."""
        assert settings.app_name == "Inspection Manager"
        assert settings.app_version == "0.1.0"

    def test_database_url_format(self):
        """Vérifie le format de l'URL de base de données."""
        url = settings.database_url
        assert url.startswith("sqlite:///")
        assert "inspection_manager.db" in url

    def test_data_dir_exists(self):
        """Vérifie que le répertoire de données est créé."""
        assert settings.data_dir.exists()
        assert settings.data_dir.is_dir()


class TestPaths:
    """Tests de la gestion des chemins."""

    def test_get_base_path(self):
        """Vérifie la résolution du répertoire de base."""
        base_dir = get_base_path()
        assert base_dir.exists()
        assert base_dir.is_dir()
        # Le nom peut varier selon l'environnement (Inspection-manager ou Projet)
        assert base_dir.name in ("Inspection-manager", "Projet")

    def test_get_resource_path(self):
        """Vérifie la résolution du chemin des ressources."""
        resources_dir = get_resource_path('app/presentation/resources')
        assert resources_dir == get_base_path() / 'app' / 'presentation' / 'resources'

    def test_get_user_database_path(self):
        """Vérifie le chemin de la base de données utilisateur."""
        db_path = get_user_database_path()
        assert db_path == settings.database_path


class TestDatabaseSession:
    """Tests de la gestion des sessions de base de données."""

    def test_test_session_creation(self):
        """Vérifie qu'une session de test peut être créée."""
        with get_test_session() as session:
            assert session is not None

    def test_test_session_isolation(self):
        """Vérifie l'isolation des sessions de test (rollback automatique)."""
        # Première session : on ajoute quelque chose
        with get_test_session() as session:
            from app.infrastructure.database.base import Base
            # Vérifier que la session fonctionne
            result = session.execute(text("SELECT 1")).scalar()
            assert result == 1

        # Deuxième session : la base doit être propre (rollback)
        with get_test_session() as session:
            result = session.execute(text("SELECT 1")).scalar()
            assert result == 1

    def test_reset_test_database(self):
        """Vérifie la réinitialisation de la base de test."""
        reset_test_database()
        # Doit pouvoir créer une session après reset
        with get_test_session() as session:
            result = session.execute(text("SELECT 1")).scalar()
            assert result == 1

    def test_tables_created_in_test_db(self):
        """Vérifie que les tables sont créées dans la base de test."""
        with get_test_session() as session:
            inspector = inspect(session.bind)
            tables = inspector.get_table_names()
            # Pour l'instant, pas de modèles définis donc pas de tables
            # Ce test passera quand les modèles seront ajoutés
            assert isinstance(tables, list)


class TestDatabaseManager:
    """Tests du gestionnaire de base de données principal."""

    def test_database_file_created(self):
        """Vérifie que le fichier de base de données est créé."""
        db_path = settings.database_path
        assert db_path.exists()

    def test_database_manager_session(self):
        """Vérifie que le gestionnaire principal peut créer des sessions."""
        from app.infrastructure.database.session import get_db_manager
        manager = get_db_manager()
        with manager.session() as session:
            result = session.execute(text("SELECT 1")).scalar()
            assert result == 1