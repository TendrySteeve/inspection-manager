"""Entité Inspection - Domaine métier."""

from dataclasses import dataclass
from datetime import date, time, datetime
from typing import Optional
from enum import Enum


class CriticiteLevel(str, Enum):
    """Niveaux de criticité pour les anomalies."""
    CRITIQUE = "Critique"
    MAJEUR = "Majeur"
    MINEUR = "Mineur"
    INFORMATION = "Information"

    @classmethod
    def values(cls) -> list[str]:
        return [c.value for c in cls]

    @classmethod
    def is_valid(cls, value: str) -> bool:
        return value in cls.values()


@dataclass(frozen=True, slots=True)
class Inspection:
    """Entité représentant une inspection d'une machine.

    Attributs:
        id: Identifiant unique (None pour nouvelle inspection).
        date_inspection: Date de l'inspection.
        heure_inspection: Heure de l'inspection.
        branche_id: ID de la branche concernée.
        machine_id: ID de la machine inspectée.
        temps_estime_minutes: Temps estimatif d'intervention en minutes (optionnel).
        commentaire: Commentaire complémentaire (optionnel).
        created_at: Date de création de l'enregistrement.
        anomalies: Liste des anomalies associées (optionnel, chargé via joinedload).
    """
    id: Optional[int]
    date_inspection: date
    heure_inspection: time
    branche_id: int
    machine_id: int
    temps_estime_minutes: Optional[int] = None
    commentaire: Optional[str] = None
    created_at: Optional[datetime] = None
    anomalies: tuple = ()

    def __post_init__(self) -> None:
        """Validations après initialisation."""
        if self.date_inspection is None:
            raise ValueError("La date d'inspection est obligatoire")
        if self.heure_inspection is None:
            raise ValueError("L'heure d'inspection est obligatoire")
        if not isinstance(self.branche_id, int) or self.branche_id <= 0:
            raise ValueError("L'ID de branche doit être un entier positif")
        if not isinstance(self.machine_id, int) or self.machine_id <= 0:
            raise ValueError("L'ID de machine doit être un entier positif")
        if self.temps_estime_minutes is not None:
            if not isinstance(self.temps_estime_minutes, int) or self.temps_estime_minutes < 0:
                raise ValueError("Le temps estimé doit être un entier positif ou nul")
            if self.temps_estime_minutes > 9999:
                raise ValueError("Le temps estimé ne peut pas dépasser 9999 minutes")
        if self.commentaire is not None and len(self.commentaire) > 2000:
            raise ValueError("Le commentaire ne peut pas dépasser 2000 caractères")

    @property
    def datetime_inspection(self) -> datetime:
        """Retourne la date et heure combinées."""
        return datetime.combine(self.date_inspection, self.heure_inspection)
