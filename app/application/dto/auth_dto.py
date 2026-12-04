"""Objets de transfert de données (DTO) pour l'authentification."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class LoginRequest:
    """Demande de connexion."""
    username: str
    password: str


@dataclass(frozen=True)
class LoginResponse:
    """Réponse de connexion réussie."""
    user_id: int
    username: str
    is_admin: bool
    created_at: datetime


@dataclass(frozen=True)
class InitAdminRequest:
    """Demande d'initialisation du premier administrateur."""
    username: str
    password: str
    password_confirm: str


@dataclass(frozen=True)
class InitAdminResponse:
    """Réponse d'initialisation administrateur."""
    user_id: int
    username: str
    created_at: datetime


@dataclass(frozen=True)
class UserInfo:
    """Informations utilisateur pour l'affichage."""
    id: int
    username: str
    is_admin: bool
    created_at: datetime
