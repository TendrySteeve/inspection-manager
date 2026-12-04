"""Modèles SQLAlchemy pour les inspections et anomalies."""

from sqlalchemy import (
    Column,
    Integer,
    Date,
    Time,
    Text,
    ForeignKey,
    UniqueConstraint,
    Index,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship, Mapped

from app.infrastructure.database.session import Base


class InspectionModel(Base):
    """Modèle ORM pour les inspections."""

    __tablename__ = "inspections"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    date_inspection: Mapped[Date] = Column(Date, nullable=False)
    heure_inspection: Mapped[Time] = Column(Time, nullable=False)
    branche_id: Mapped[int] = Column(Integer, ForeignKey("branches.id", ondelete="RESTRICT"), nullable=False)
    machine_id: Mapped[int] = Column(Integer, ForeignKey("machines.id", ondelete="RESTRICT"), nullable=False)
    temps_estime_minutes: Mapped[int | None] = Column(Integer, nullable=True)
    commentaire: Mapped[str | None] = Column(Text, nullable=True)
    created_at: Mapped[DateTime] = Column(DateTime, server_default=func.now(), nullable=False)

    # Relations
    branche: Mapped["BrancheModel"] = relationship("BrancheModel", back_populates="inspections", lazy="selectin")
    machine: Mapped["MachineModel"] = relationship("MachineModel", back_populates="inspections", lazy="selectin")
    anomalies: Mapped[list["AnomalieModel"]] = relationship(
        "AnomalieModel",
        back_populates="inspection",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="AnomalieModel.id",
    )

    # Index pour les requêtes fréquentes
    __table_args__ = (
        Index("ix_inspections_date", "date_inspection"),
        Index("ix_inspections_branche", "branche_id"),
        Index("ix_inspections_machine", "machine_id"),
        Index("ix_inspections_machine_date", "machine_id", "date_inspection"),
        # Empêcher les doublons même machine + même date/heure
        UniqueConstraint("machine_id", "date_inspection", "heure_inspection", name="uq_inspection_machine_datetime"),
    )

    def __repr__(self) -> str:
        return f"<InspectionModel(id={self.id}, machine_id={self.machine_id}, date={self.date_inspection})>"


class AnomalieModel(Base):
    """Modèle ORM pour les anomalies."""

    __tablename__ = "anomalies"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    inspection_id: Mapped[int] = Column(
        Integer,
        ForeignKey("inspections.id", ondelete="CASCADE"),
        nullable=False,
    )
    description: Mapped[str] = Column(Text, nullable=False)
    criticite: Mapped[str] = Column(Text, nullable=False)
    created_at: Mapped[DateTime] = Column(DateTime, server_default=func.now(), nullable=False)

    # Relation
    inspection: Mapped["InspectionModel"] = relationship("InspectionModel", back_populates="anomalies", lazy="selectin")

    # Index
    __table_args__ = (
        Index("ix_anomalies_inspection", "inspection_id"),
        Index("ix_anomalies_criticite", "criticite"),
    )

    def __repr__(self) -> str:
        return f"<AnomalieModel(id={self.id}, inspection_id={self.inspection_id}, criticite={self.criticite})>"
