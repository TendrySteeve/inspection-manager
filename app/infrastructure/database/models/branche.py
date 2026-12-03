"""Modèle ORM pour la table branches."""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.infrastructure.database.base import Base


class BrancheModel(Base):
    """Modèle SQLAlchemy pour la persistance des branches.

    Table: branches
    - id: clé primaire auto-incrémentée
    - nom: nom unique de la branche, indexé pour recherche rapide
    - created_at: horodatage de création (géré par la base)
    """

    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String(100), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self) -> str:
        return f"<BrancheModel(id={self.id}, nom='{self.nom}')>"