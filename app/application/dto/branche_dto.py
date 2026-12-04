"""Objets de transfert de données (DTO) pour la gestion des branches."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class BrancheCreateRequest:
    """Demande de création d'une branche."""
    nom: str


@dataclass(frozen=True)
class BrancheUpdateRequest:
    """Demande de modification d'une branche."""
    id: int
    nom: str


@dataclass(frozen=True)
class BrancheResponse:
    """Réponse avec les informations d'une branche."""
    id: int
    nom: str
    created_at: datetime


@dataclass(frozen=True)
class BrancheListResponse:
    """Réponse pour une liste de branches."""
    branches: list[BrancheResponse]
    total: int
