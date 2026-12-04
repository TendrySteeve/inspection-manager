"""Entité métier représentant un utilisateur."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class User:
    """Entité utilisateur (couche domaine).

    Attributes:
        id: Identifiant unique (None pour un nouvel utilisateur non persisté).
        username: Identifiant de connexion (unique).
        password_hash: Hash bcrypt du mot de passe (jamais le mot de passe en clair).
        created_at: Date de création du compte.
        is_admin: Indique si l'utilisateur est administrateur (seul rôle prévu).
    """

    id: int | None
    username: str
    password_hash: str
    created_at: datetime
    is_admin: bool = True

    def __post_init__(self) -> None:
        """Validations de base sur l'entité."""
        if not self.username or not self.username.strip():
            raise ValueError("Le nom d'utilisateur ne peut pas être vide")
        if not self.password_hash:
            raise ValueError("Le hash de mot de passe ne peut pas être vide")
        if len(self.username) > 50:
            raise ValueError("Le nom d'utilisateur ne peut pas dépasser 50 caractères")
        if len(self.username) < 3:
            raise ValueError("Le nom d'utilisateur doit contenir au moins 3 caractères")
