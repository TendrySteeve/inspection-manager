"""Objets de transfert de données (DTO) pour la gestion des machines."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class MachineCreateRequest:
    """Demande de création d'une machine."""
    nom: str
    branche_id: int
    numero_serie: Optional[str] = None
    modele: Optional[str] = None


@dataclass(frozen=True)
class MachineUpdateRequest:
    """Demande de modification d'une machine."""
    id: int
    nom: str
    branche_id: int
    numero_serie: Optional[str] = None
    modele: Optional[str] = None


@dataclass(frozen=True)
class MachineResponse:
    """Réponse avec les informations d'une machine."""
    id: int
    nom: str
    branche_id: int
    branche_nom: str | None = None  # Pour affichage
    numero_serie: Optional[str] = None
    modele: Optional[str] = None
    created_at: datetime | None = None


@dataclass(frozen=True)
class MachineListResponse:
    """Réponse pour une liste de machines."""
    machines: list[MachineResponse]
    total: int
