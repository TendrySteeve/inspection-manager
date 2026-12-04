"""DTOs pour les inspections et anomalies."""

from dataclasses import dataclass
from datetime import date, time, datetime
from typing import Optional, List

from app.domain.entities.inspection import CriticiteLevel
from app.domain.exceptions.inspection import (
    InvalidAnomalieDataError,
    InvalidCriticiteError,
    InvalidInspectionDataError,
    InvalidTempsEstimeError,
)


@dataclass(frozen=True, slots=True)
class AnomalieDTO:
    """DTO pour une anomalie (pour les formulaires et réponses)."""
    id: Optional[int] = None
    description: str = ""
    criticite: str = CriticiteLevel.MINEUR.value

    def __post_init__(self) -> None:
        if not self.description or not self.description.strip():
            raise InvalidAnomalieDataError("La description de l'anomalie ne peut pas être vide")
        if len(self.description) > 1000:
            raise InvalidAnomalieDataError("La description ne peut pas dépasser 1000 caractères")
        if not CriticiteLevel.is_valid(self.criticite):
            valid = ", ".join(CriticiteLevel.values())
            raise InvalidCriticiteError(f"Criticité invalide. Valeurs autorisées : {valid}")

    @property
    def description_stripped(self) -> str:
        return self.description.strip()


@dataclass(frozen=True, slots=True)
class InspectionCreateRequest:
    """Requête de création d'une inspection."""
    date_inspection: date
    heure_inspection: time
    branche_id: int
    machine_id: int
    temps_estime_minutes: Optional[int] = None
    commentaire: Optional[str] = None
    anomalies: List[AnomalieDTO] = None

    def __post_init__(self) -> None:
        if self.anomalies is None:
            object.__setattr__(self, 'anomalies', [])
        if self.commentaire is not None and len(self.commentaire) > 2000:
            raise InvalidInspectionDataError("Le commentaire ne peut pas dépasser 2000 caractères")
        if self.temps_estime_minutes is not None:
            if self.temps_estime_minutes < 0 or self.temps_estime_minutes > 9999:
                raise InvalidTempsEstimeError("Le temps estimé doit être entre 0 et 9999 minutes")


@dataclass(frozen=True, slots=True)
class InspectionUpdateRequest:
    """Requête de modification d'une inspection."""
    id: int
    date_inspection: date
    heure_inspection: time
    branche_id: int
    machine_id: int
    temps_estime_minutes: Optional[int] = None
    commentaire: Optional[str] = None
    anomalies: List[AnomalieDTO] = None

    def __post_init__(self) -> None:
        if self.anomalies is None:
            object.__setattr__(self, 'anomalies', [])
        if self.commentaire is not None and len(self.commentaire) > 2000:
            raise InvalidInspectionDataError("Le commentaire ne peut pas dépasser 2000 caractères")
        if self.temps_estime_minutes is not None:
            if self.temps_estime_minutes < 0 or self.temps_estime_minutes > 9999:
                raise InvalidTempsEstimeError("Le temps estimé doit être entre 0 et 9999 minutes")


@dataclass(frozen=True, slots=True)
class AnomalieResponse:
    """Réponse pour une anomalie."""
    id: int
    inspection_id: int
    description: str
    criticite: str
    created_at: datetime

    @property
    def criticite_badge_class(self) -> str:
        """Classe CSS pour le badge de criticité."""
        return self.criticite.lower().replace("é", "e")


@dataclass(frozen=True, slots=True)
class InspectionResponse:
    """Réponse pour une inspection."""
    id: int
    date_inspection: date
    heure_inspection: time
    branche_id: int
    branche_nom: Optional[str]
    machine_id: int
    machine_nom: Optional[str]
    temps_estime_minutes: Optional[int]
    commentaire: Optional[str]
    created_at: datetime
    anomalies: List[AnomalieResponse] = None

    def __post_init__(self) -> None:
        if self.anomalies is None:
            object.__setattr__(self, 'anomalies', [])

    @property
    def datetime_inspection(self) -> datetime:
        return datetime.combine(self.date_inspection, self.heure_inspection)

    @property
    def temps_estime_formatted(self) -> str:
        """Formate le temps estimé en format lisible."""
        if self.temps_estime_minutes is None:
            return ""
        if self.temps_estime_minutes < 60:
            return f"{self.temps_estime_minutes} min"
        hours = self.temps_estime_minutes // 60
        minutes = self.temps_estime_minutes % 60
        if minutes == 0:
            return f"{hours} h"
        return f"{hours} h {minutes} min"

    @property
    def has_critique_anomalies(self) -> bool:
        return any(a.criticite == CriticiteLevel.CRITIQUE.value for a in self.anomalies)

    @property
    def max_criticite(self) -> str:
        """Retourne la criticité maximale parmi les anomalies."""
        if not self.anomalies:
            return CriticiteLevel.INFORMATION.value
        priority = {
            CriticiteLevel.CRITIQUE.value: 4,
            CriticiteLevel.MAJEUR.value: 3,
            CriticiteLevel.MINEUR.value: 2,
            CriticiteLevel.INFORMATION.value: 1,
        }
        return max(self.anomalies, key=lambda a: priority.get(a.criticite, 0)).criticite


@dataclass(frozen=True, slots=True)
class InspectionListResponse:
    """Réponse pour une liste paginée d'inspections."""
    inspections: List[InspectionResponse]
    total: int
    page: int
    page_size: int

    @property
    def total_pages(self) -> int:
        if self.page_size <= 0:
            return 0
        return (self.total + self.page_size - 1) // self.page_size

    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages

    @property
    def has_prev(self) -> bool:
        return self.page > 1
