"""Modèle ORM pour la table machines."""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, Mapped
from app.infrastructure.database.base import Base


class MachineModel(Base):
    """Modèle SQLAlchemy pour la persistance des machines.

    Table: machines
    - id: clé primaire auto-incrémentée
    - nom: nom de la machine, unique par branche (index composé)
    - branche_id: clé étrangère vers branches (NOT NULL)
    - numero_serie: numéro de série (optionnel)
    - modele: modèle de la machine (optionnel)
    - created_at: horodatage de création (géré par la base)
    """

    __tablename__ = "machines"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    nom: Mapped[str] = Column(String(100), nullable=False)
    branche_id: Mapped[int] = Column(Integer, ForeignKey("branches.id", ondelete="RESTRICT"), nullable=False, index=True)
    numero_serie: Mapped[str | None] = Column(String(50), nullable=True)
    modele: Mapped[str | None] = Column(String(100), nullable=True)
    created_at: Mapped[DateTime] = Column(DateTime, nullable=False, server_default=func.now())

    # Relations
    branche: Mapped["BrancheModel"] = relationship("BrancheModel", back_populates="machines", lazy="selectin")
    inspections: Mapped[list["InspectionModel"]] = relationship("InspectionModel", back_populates="machine", lazy="dynamic")

    # Contrainte d'unicité : nom unique par branche
    __table_args__ = (
        Index("ix_machines_nom_branche", "nom", "branche_id", unique=True),
    )

    def __repr__(self) -> str:
        return f"<MachineModel(id={self.id}, nom='{self.nom}', branche_id={self.branche_id})>"
