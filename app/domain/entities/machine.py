"""Entité métier représentant une machine."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Machine:
    """Entité machine (couche domaine).

    Attributes:
        id: Identifiant unique (None pour une nouvelle machine non persistée).
        nom: Nom/identifiant de la machine (requis).
        branche_id: ID de la branche de rattachement (requis).
        numero_serie: Numéro de série (optionnel).
        modele: Modèle de la machine (optionnel).
        created_at: Date de création.
    """

    id: int | None
    nom: str
    branche_id: int
    numero_serie: str | None = None
    modele: str | None = None
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        """Validations de base sur l'entité."""
        if not self.nom or not self.nom.strip():
            raise ValueError("Le nom de la machine ne peut pas être vide")
        if len(self.nom) > 100:
            raise ValueError("Le nom de la machine ne peut pas dépasser 100 caractères")
        if len(self.nom.strip()) < 2:
            raise ValueError("Le nom de la machine doit contenir au moins 2 caractères")
        if self.branche_id is None or self.branche_id <= 0:
            raise ValueError("La machine doit être rattachée à une branche valide")
        if self.numero_serie is not None and len(self.numero_serie) > 50:
            raise ValueError("Le numéro de série ne peut pas dépasser 50 caractères")
        if self.modele is not None and len(self.modele) > 100:
            raise ValueError("Le modèle ne peut pas dépasser 100 caractères")
