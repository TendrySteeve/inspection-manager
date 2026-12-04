"""Modèle ORM pour la table branches."""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, Mapped
from app.infrastructure.database.base import Base


class BrancheModel(Base):
    """Modèle SQLAlchemy pour la persistance des branches.

    Table: branches
    - id: clé primaire auto-incrémentée
    - nom: nom unique de la branche, indexé pour recherche rapide
    - created_at: horodatage de création (géré par la base)
    """

    __tablename__ = "branches"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    nom: Mapped[str] = Column(String(100), unique=True, nullable=False, index=True)
    created_at: Mapped[DateTime] = Column(DateTime, nullable=False, server_default=func.now())

    # Relations
    machines: Mapped[list["MachineModel"]] = relationship("MachineModel", back_populates="branche", lazy="dynamic")
    inspections: Mapped[list["InspectionModel"]] = relationship("InspectionModel", back_populates="branche", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<BrancheModel(id={self.id}, nom='{self.nom}')>"
