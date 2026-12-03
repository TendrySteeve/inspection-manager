"""Tests unitaires du modèle utilisateur et de la sécurité."""

import pytest
from datetime import datetime

from app.domain.entities.user import User
from app.domain.exceptions.auth import (
    WeakPasswordError,
    InvalidUsernameError,
)
from app.infrastructure.security import (
    hash_password,
    verify_password,
    validate_password,
    validate_username,
    MIN_PASSWORD_LENGTH,
    MAX_PASSWORD_LENGTH,
    MIN_USERNAME_LENGTH,
    MAX_USERNAME_LENGTH,
)


class TestUserEntity:
    """Tests de l'entité User."""

    def test_valid_user_creation(self):
        """Création d'un utilisateur valide."""
        user = User(
            id=1,
            username="admin",
            password_hash="$2b$12$hash...",
            created_at=datetime.now(),
            is_admin=True,
        )
        assert user.id == 1
        assert user.username == "admin"
        assert user.is_admin is True

    def test_user_without_id(self):
        """Utilisateur non persisté (id=None)."""
        user = User(
            id=None,
            username="testuser",
            password_hash="$2b$12$hash...",
            created_at=datetime.now(),
        )
        assert user.id is None

    def test_empty_username_raises(self):
        """Nom d'utilisateur vide lève une erreur."""
        with pytest.raises(ValueError, match="ne peut pas être vide"):
            User(
                id=1,
                username="",
                password_hash="hash",
                created_at=datetime.now(),
            )

    def test_whitespace_username_raises(self):
        """Nom d'utilisateur avec seulement des espaces lève une erreur."""
        with pytest.raises(ValueError, match="ne peut pas être vide"):
            User(
                id=1,
                username="   ",
                password_hash="hash",
                created_at=datetime.now(),
            )

    def test_username_too_long_raises(self):
        """Nom d'utilisateur > 50 caractères lève une erreur."""
        with pytest.raises(ValueError, match="50 caractères"):
            User(
                id=1,
                username="a" * 51,
                password_hash="hash",
                created_at=datetime.now(),
            )

    def test_username_too_short_raises(self):
        """Nom d'utilisateur < 3 caractères lève une erreur."""
        with pytest.raises(ValueError, match="3 caractères"):
            User(
                id=1,
                username="ab",
                password_hash="hash",
                created_at=datetime.now(),
            )

    def test_empty_password_hash_raises(self):
        """Hash vide lève une erreur."""
        with pytest.raises(ValueError, match="hash de mot de passe"):
            User(
                id=1,
                username="validuser",
                password_hash="",
                created_at=datetime.now(),
            )


class TestPasswordHashing:
    """Tests du hachage et vérification des mots de passe."""

    def test_hash_password_returns_string(self):
        """Le hash est une chaîne de caractères."""
        hashed = hash_password("monMotDePasse123")
        assert isinstance(hashed, str)
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # Format bcrypt

    def test_verify_password_correct(self):
        """Vérification réussie avec le bon mot de passe."""
        password = "monMotDePasse123"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect(self):
        """Vérification échoue avec un mauvais mot de passe."""
        hashed = hash_password("bonMotDePasse")
        assert verify_password("mauvaisMotDePasse", hashed) is False

    def test_hash_is_different_each_time(self):
        """Chaque hash est unique (salt aléatoire)."""
        password = "samePassword"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2
        # Mais les deux vérifient le même mot de passe
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True

    def test_verify_password_invalid_hash(self):
        """Vérification avec un hash invalide retourne False."""
        assert verify_password("password", "not-a-valid-hash") is False
        assert verify_password("password", "") is False


class TestPasswordValidation:
    """Tests de la validation de la politique de mot de passe."""

    def test_valid_password(self):
        """Mot de passe valide passe la validation."""
        validate_password("password123")  # 11 caractères
        validate_password("a" * MIN_PASSWORD_LENGTH)
        validate_password("a" * MAX_PASSWORD_LENGTH)

    def test_empty_password_raises(self):
        """Mot de passe vide lève une erreur."""
        with pytest.raises(WeakPasswordError, match="vide"):
            validate_password("")

    def test_password_too_short_raises(self):
        """Mot de passe trop court lève une erreur."""
        with pytest.raises(WeakPasswordError, match=str(MIN_PASSWORD_LENGTH)):
            validate_password("a" * (MIN_PASSWORD_LENGTH - 1))

    def test_password_too_long_raises(self):
        """Mot de passe trop long lève une erreur."""
        with pytest.raises(WeakPasswordError, match=str(MAX_PASSWORD_LENGTH)):
            validate_password("a" * (MAX_PASSWORD_LENGTH + 1))


class TestUsernameValidation:
    """Tests de la validation du nom d'utilisateur."""

    def test_valid_usernames(self):
        """Noms d'utilisateur valides."""
        validate_username("admin")
        validate_username("user123")
        validate_username("test_user")
        validate_username("test-user")
        validate_username("Admin123")
        validate_username("a" * MIN_USERNAME_LENGTH)
        validate_username("a" * MAX_USERNAME_LENGTH)

    def test_empty_username_raises(self):
        """Nom d'utilisateur vide lève une erreur."""
        with pytest.raises(InvalidUsernameError, match="vide"):
            validate_username("")

    def test_whitespace_username_raises(self):
        """Nom d'utilisateur avec espaces lève une erreur."""
        with pytest.raises(InvalidUsernameError, match="vide"):
            validate_username("   ")

    def test_username_too_short_raises(self):
        """Nom d'utilisateur trop court lève une erreur."""
        with pytest.raises(InvalidUsernameError, match=str(MIN_USERNAME_LENGTH)):
            validate_username("a" * (MIN_USERNAME_LENGTH - 1))

    def test_username_too_long_raises(self):
        """Nom d'utilisateur trop long lève une erreur."""
        with pytest.raises(InvalidUsernameError, match=str(MAX_USERNAME_LENGTH)):
            validate_username("a" * (MAX_USERNAME_LENGTH + 1))

    def test_invalid_characters_raise(self):
        """Caractères invalides lèvent une erreur."""
        invalid_usernames = [
            "user@name",    # @
            "user name",    # espace
            "user.name",    # point
            "user/name",    # slash
            "user#name",    # dièse
            "user$name",    # dollar
        ]
        for username in invalid_usernames:
            with pytest.raises(InvalidUsernameError):
                validate_username(username)