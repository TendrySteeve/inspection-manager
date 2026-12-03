"""Gestion des sessions de base de données pour les tests et l'application."""

from contextlib import contextmanager
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.infrastructure.database.base import Base, DatabaseManager
from app.config.settings import settings


# Gestionnaire pour l'application principale (fichier SQLite persistant)
_db_manager: DatabaseManager | None = None


def get_db_manager() -> DatabaseManager:
    """Retourne le gestionnaire de base de données global (singleton)."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager(settings.database_url)
    return _db_manager


def init_database() -> None:
    """Initialise la base de données (crée les tables si nécessaire).

    Importe les modèles pour qu'ils soient enregistrés dans Base.metadata
    avant la création des tables.
    """
    # Import des modèles pour enregistrer les tables
    from app.infrastructure.database import models  # noqa: F401
    manager = get_db_manager()
    manager.create_all()


@contextmanager
def get_session() -> Session:
    """
    Fournit une session pour l'application principale.

    Usage:
        with get_session() as session:
            repository = SomeRepository(session)
            ...
    """
    manager = get_db_manager()
    with manager.session() as session:
        yield session


# --- Pour les tests ---

_test_engine = None
_test_session_factory = None


def get_test_engine(database_url: str = "sqlite:///:memory:"):
    """Crée un moteur pour les tests (en mémoire par défaut)."""
    global _test_engine
    if _test_engine is None:
        _test_engine = create_engine(
            database_url,
            echo=False,
            pool_pre_ping=True,
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(_test_engine)
    return _test_engine


def get_test_session_factory(database_url: str = "sqlite:///:memory:"):
    """Retourne une fabrique de sessions pour les tests."""
    global _test_session_factory
    if _test_session_factory is None:
        engine = get_test_engine(database_url)
        _test_session_factory = sessionmaker(
            bind=engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
        )
    return _test_session_factory


@contextmanager
def get_test_session(database_url: str = "sqlite:///:memory:") -> Session:
    """
    Fournit une session isolée pour les tests.

    Chaque appel crée une nouvelle session avec sa propre transaction.
    La base en mémoire est partagée mais les transactions sont isolées.

    Usage:
        with get_test_session() as session:
            # test code
            ...
    """
    factory = get_test_session_factory(database_url)
    session = factory()
    try:
        yield session
        session.rollback()  # Rollback par défaut pour isoler les tests
    finally:
        session.close()


def reset_test_database() -> None:
    """Réinitialise la base de test (drop + create)."""
    global _test_engine, _test_session_factory
    if _test_engine is not None:
        Base.metadata.drop_all(_test_engine)
        Base.metadata.create_all(_test_engine)