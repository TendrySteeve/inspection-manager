"""Tests unitaires du service d'authentification."""

import pytest
from contextlib import contextmanager
from sqlalchemy.orm import Session

from app.application.services.auth_service import AuthService
from app.application.dto.auth_dto import LoginRequest, InitAdminRequest
from app.domain.exceptions.auth import (
    InvalidCredentialsError,
    AdminAlreadyInitializedError,
    WeakPasswordError,
    InvalidUsernameError,
)
from app.infrastructure.database.session import get_test_session_factory, reset_test_database
from app.infrastructure.security import hash_password


@contextmanager
def shared_session_context(session: Session):
    """Context manager qui rend la session sans commit/rollback à la sortie."""
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    # Pas de commit ni rollback automatique - le test gère la transaction


class TestAuthService:
    """Tests du AuthService."""

    def setup_method(self):
        """Réinitialise la base et crée une session partagée pour le test."""
        reset_test_database()
        # Session unique pour tout le test
        self._shared_session = get_test_session_factory()()
        # Factory qui retourne un context manager "pass-through"
        self._session_factory = lambda: shared_session_context(self._shared_session)
        self.service = AuthService(session_factory=self._session_factory)

    def teardown_method(self):
        """Ferme la session partagée."""
        self._shared_session.close()

    def test_requires_initialization_true_initially(self):
        """Première installation nécessite initialisation."""
        assert self.service.requires_initialization() is True

    def test_requires_initialization_false_after_init(self):
        """Après initialisation, plus nécessaire."""
        request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        self.service.initialize_admin(request)
        # La session est la même, les données sont là
        assert self.service.requires_initialization() is False

    def test_initialize_admin_success(self):
        """Initialisation admin réussie."""
        request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        response = self.service.initialize_admin(request)

        assert response.user_id is not None
        assert response.username == "admin"
        assert response.created_at is not None

    def test_initialize_admin_password_mismatch_raises(self):
        """Mots de passe différents lève une erreur."""
        request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="different",
        )
        with pytest.raises(ValueError, match="correspondent pas"):
            self.service.initialize_admin(request)

    def test_initialize_admin_weak_password_raises(self):
        """Mot de passe trop faible lève une erreur."""
        request = InitAdminRequest(
            username="admin",
            password="short",
            password_confirm="short",
        )
        with pytest.raises(WeakPasswordError):
            self.service.initialize_admin(request)

    def test_initialize_admin_invalid_username_raises(self):
        """Nom d'utilisateur invalide lève une erreur."""
        request = InitAdminRequest(
            username="ab",  # trop court
            password="password123",
            password_confirm="password123",
        )
        with pytest.raises(InvalidUsernameError):
            self.service.initialize_admin(request)

    def test_initialize_admin_twice_raises(self):
        """Deuxième initialisation lève une erreur."""
        request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        self.service.initialize_admin(request)

        # Deuxième tentative
        with pytest.raises(AdminAlreadyInitializedError):
            self.service.initialize_admin(request)

    def test_login_success(self):
        """Connexion réussie."""
        # D'abord initialiser l'admin
        init_request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        self.service.initialize_admin(init_request)

        # Puis se connecter
        login_request = LoginRequest(username="admin", password="password123")
        response = self.service.login(login_request)

        assert response.user_id is not None
        assert response.username == "admin"
        assert response.is_admin is True
        assert self.service.is_authenticated is True
        assert self.service.current_user is not None
        assert self.service.current_user.username == "admin"

    def test_login_wrong_password_raises(self):
        """Mauvais mot de passe lève une erreur."""
        init_request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        self.service.initialize_admin(init_request)

        login_request = LoginRequest(username="admin", password="wrongpassword")
        with pytest.raises(InvalidCredentialsError, match="Identifiants invalides"):
            self.service.login(login_request)

    def test_login_nonexistent_user_raises(self):
        """Utilisateur inexistant lève une erreur (même message)."""
        init_request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        self.service.initialize_admin(init_request)

        login_request = LoginRequest(username="inexistant", password="password123")
        with pytest.raises(InvalidCredentialsError, match="Identifiants invalides"):
            self.service.login(login_request)

    def test_login_invalid_username_format_raises(self):
        """Format username invalide lève une erreur."""
        init_request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        self.service.initialize_admin(init_request)

        # Username avec caractère invalide
        login_request = LoginRequest(username="user@name", password="password123")
        with pytest.raises(InvalidUsernameError):
            self.service.login(login_request)

    def test_logout(self):
        """Déconnexion."""
        init_request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        self.service.initialize_admin(init_request)

        login_request = LoginRequest(username="admin", password="password123")
        self.service.login(login_request)

        assert self.service.is_authenticated is True

        self.service.logout()

        assert self.service.is_authenticated is False
        assert self.service.current_user is None

    def test_get_user_info(self):
        """Récupération infos utilisateur."""
        init_request = InitAdminRequest(
            username="admin",
            password="password123",
            password_confirm="password123",
        )
        self.service.initialize_admin(init_request)

        login_request = LoginRequest(username="admin", password="password123")
        response = self.service.login(login_request)

        user_info = self.service.get_user_info(response.user_id)
        assert user_info is not None
        assert user_info.id == response.user_id
        assert user_info.username == "admin"
        assert user_info.is_admin is True

    def test_get_user_info_nonexistent(self):
        """Infos utilisateur inexistant retourne None."""
        user_info = self.service.get_user_info(999)
        assert user_info is None