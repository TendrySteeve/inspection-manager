"""Base SQLAlchemy et configuration du moteur."""

from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from app.config.settings import settings


class Base(DeclarativeBase):
    """Classe de base pour tous les modèles ORM."""
    pass


class DatabaseManager:
    """Gestionnaire centralisé de la connexion à la base de données."""

    def __init__(self, database_url: str | None = None):
        self._database_url = database_url or settings.database_url
        self._engine = None
        self._session_factory = None

    @property
    def engine(self):
        """Moteur SQLAlchemy (créé à la première utilisation)."""
        if self._engine is None:
            self._engine = create_engine(
                self._database_url,
                echo=False,  # Mettre à True pour debug SQL
                pool_pre_ping=True,
                connect_args={"check_same_thread": False},  # Nécessaire pour SQLite
            )
        return self._engine

    @property
    def session_factory(self):
        """Fabrique de sessions SQLAlchemy."""
        if self._session_factory is None:
            self._session_factory = sessionmaker(
                bind=self.engine,
                autocommit=False,
                autoflush=False,
                expire_on_commit=False,
            )
        return self._session_factory

    def create_session(self) -> Session:
        """Crée une nouvelle session."""
        return self.session_factory()

    @contextmanager
    def session(self):
        """
        Gestionnaire de contexte pour une session avec commit/rollback automatique.

        Usage:
            with db_manager.session() as session:
                session.add(entity)
                # commit automatique si pas d'exception
        """
        session = self.create_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def create_all(self) -> None:
        """Crée toutes les tables (si elles n'existent pas)."""
        Base.metadata.create_all(self.engine)

    def drop_all(self) -> None:
        """Supprime toutes les tables (ATTENTION: destructif)."""
        Base.metadata.drop_all(self.engine)


# Instance globale du gestionnaire de base de données
db_manager = DatabaseManager()
