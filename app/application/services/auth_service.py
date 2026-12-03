"""Service d'authentification et gestion du compte administrateur."""

from contextlib import contextmanager
from typing import Callable, ContextManager
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_session as default_get_session
from app.application.dto.auth_dto import (
    LoginRequest,
    LoginResponse,
    InitAdminRequest,
    InitAdminResponse,
    UserInfo,
)
from app.domain.exceptions.auth import (
    InvalidCredentialsError,
    AdminAlreadyInitializedError,
    UserNotFoundError,
    WeakPasswordError,
    InvalidUsernameError,
)
from app.infrastructure.database.repositories import UserRepository
from app.infrastructure.security import hash_password, verify_password, validate_password, validate_username
from app.domain.entities.user import User
from datetime import datetime


# Type pour une fabrique de session (context manager)
SessionFactory = Callable[[], ContextManager[Session]]


class AuthService:
    """Service métier pour l'authentification.

    Responsabilités :
    - Initialisation du premier compte administrateur (une seule fois)
    - Connexion / vérification des identifiants
    - Gestion de la session applicative (représentation de l'utilisateur connecté)

    L'injection de dépendance pour la session permet d'utiliser une base de test
    sans modifier le code de production.
    """

    def __init__(self, session_factory: SessionFactory | None = None):
        self._session_factory = session_factory or default_get_session
        self._current_user: UserInfo | None = None

    @property
    def current_user(self) -> UserInfo | None:
        """Utilisateur actuellement connecté (None si non connecté)."""
        return self._current_user

    @property
    def is_authenticated(self) -> bool:
        """Indique si un utilisateur est connecté."""
        return self._current_user is not None

    def initialize_admin(self, request: InitAdminRequest) -> InitAdminResponse:
        """Initialise le premier compte administrateur.

        Ne fonctionne que si aucun administrateur n'existe encore.

        Args:
            request: Données d'initialisation (username, password, confirmation).

        Returns:
            Réponse avec les infos du compte créé.

        Raises:
            AdminAlreadyInitializedError: Si un admin existe déjà.
            InvalidUsernameError: Si le nom d'utilisateur est invalide.
            WeakPasswordError: Si le mot de passe est trop faible.
            ValueError: Si les mots de passe ne correspondent pas.
        """
        # Vérifier correspondance des mots de passe
        if request.password != request.password_confirm:
            raise ValueError("Les mots de passe ne correspondent pas")

        # Validations
        validate_username(request.username)
        validate_password(request.password)

        with self._session_factory() as session:
            repo = UserRepository(session)

            # Vérifier qu'aucun admin n'existe déjà
            existing_admin = repo.get_admin_user()
            if existing_admin is not None:
                raise AdminAlreadyInitializedError(
                    "Le compte administrateur a déjà été initialisé"
                )

            # Créer l'utilisateur
            password_hash = hash_password(request.password)
            user = User(
                id=None,
                username=request.username.strip(),
                password_hash=password_hash,
                created_at=datetime.now(),
                is_admin=True,
            )
            created_user = repo.create(user)

            return InitAdminResponse(
                user_id=created_user.id,
                username=created_user.username,
                created_at=created_user.created_at,
            )

    def login(self, request: LoginRequest) -> LoginResponse:
        """Authentifie un utilisateur.

        Args:
            request: Identifiants de connexion.

        Returns:
            Réponse avec infos utilisateur et token de session.

        Raises:
            InvalidCredentialsError: Si identifiants invalides.
            InvalidUsernameError: Si le nom d'utilisateur est invalide (format).
        """
        validate_username(request.username)

        with self._session_factory() as session:
            repo = UserRepository(session)
            user = repo.get_by_username(request.username.strip())

            if user is None:
                # Ne pas révéler si l'utilisateur existe ou non
                raise InvalidCredentialsError("Identifiants invalides")

            if not verify_password(request.password, user.password_hash):
                raise InvalidCredentialsError("Identifiants invalides")

            # Créer la session applicative
            user_info = UserInfo(
                id=user.id,
                username=user.username,
                is_admin=user.is_admin,
                created_at=user.created_at,
            )
            self._current_user = user_info

            return LoginResponse(
                user_id=user.id,
                username=user.username,
                is_admin=user.is_admin,
                created_at=user.created_at,
            )

    def logout(self) -> None:
        """Déconnecte l'utilisateur courant."""
        self._current_user = None

    def get_user_info(self, user_id: int) -> UserInfo | None:
        """Récupère les infos d'un utilisateur par ID (pour affichage)."""
        with self._session_factory() as session:
            repo = UserRepository(session)
            user = repo.get_by_id(user_id)
            if user is None:
                return None
            return UserInfo(
                id=user.id,
                username=user.username,
                is_admin=user.is_admin,
                created_at=user.created_at,
            )

    def requires_initialization(self) -> bool:
        """Vérifie si l'initialisation administrateur est requise (premier lancement)."""
        with self._session_factory() as session:
            repo = UserRepository(session)
            return repo.get_admin_user() is None