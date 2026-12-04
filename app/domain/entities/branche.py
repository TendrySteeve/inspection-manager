"""Entité métier représentant une branche."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Branche:
    """Entité branche (couche domaine).

    Attributes:
        id: Identifiant unique (None pour une nouvelle branche non persistée).
        nom: Nom de la branche (unique, requis).
        created_at: Date de création.
    """

    id: int | None
    nom: str
    created_at: datetime

    def __post_init__(self) -> None:
        """Validations de base sur l'entité."""
        if not self.nom or not self.nom.strip():
            raise ValueError("Le nom de la branche ne peut pas être vide")
        if len(self.nom) > 100:
            raise ValueError("Le nom de la branche ne peut pas dépasser 100 caractères")
        if len(self.nom.strip()) < 2:
            raise ValueError("Le nom de la branche doit contenir au moins 2 caractères")
