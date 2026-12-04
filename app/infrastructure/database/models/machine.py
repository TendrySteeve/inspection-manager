"""Modèle ORM pour la table machines."""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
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

    id = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String(100), nullable=False)
    branche_id = Column(Integer, ForeignKey("branches.id", ondelete="RESTRICT"), nullable=False, index=True)
    numero_serie = Column(String(50), nullable=True)
    modele = Column(String(100), nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    # Relation vers la branche (pour navigation ORM)
    branche = relationship("BrancheModel", backref="machines")

    # Contrainte d'unicité : nom unique par branche
    __table_args__ = (
        Index("ix_machines_nom_branche", "nom", "branche_id", unique=True),
    )

    def __repr__(self) -> str:
        return f"<MachineModel(id={self.id}, nom='{self.nom}', branche_id={self.branche_id})>"