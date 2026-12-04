"""Entité Anomalie - Domaine métier."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from app.domain.entities.inspection import CriticiteLevel
from app.domain.exceptions.inspection import InvalidCriticiteError


@dataclass(frozen=True, slots=True)
class Anomalie:
    """Entité représentant une anomalie constatée lors d'une inspection.

    Attributs:
        id: Identifiant unique (None pour nouvelle anomalie).
        inspection_id: ID de l'inspection parente (None lors de la création avant inspection).
        description: Description de l'anomalie.
        criticite: Niveau de criticité (Critique, Majeur, Mineur, Information).
        created_at: Date de création de l'enregistrement.
    """
    id: Optional[int]
    inspection_id: Optional[int]
    description: str
    criticite: str
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        """Validations après initialisation."""
        if self.inspection_id is not None:
            if not isinstance(self.inspection_id, int) or self.inspection_id <= 0:
                raise ValueError("L'ID d'inspection doit être un entier positif")
        if not self.description or not self.description.strip():
            raise ValueError("La description de l'anomalie ne peut pas être vide")
        if len(self.description) > 1000:
            raise ValueError("La description ne peut pas dépasser 1000 caractères")
        if not CriticiteLevel.is_valid(self.criticite):
            valid = ", ".join(CriticiteLevel.values())
            raise InvalidCriticiteError(f"Criticité invalide. Valeurs autorisées : {valid}")

    @property
    def description_stripped(self) -> str:
        """Description sans espaces superflus."""
        return self.description.strip()
