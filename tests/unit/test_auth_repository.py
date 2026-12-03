"""Tests unitaires du repository utilisateur."""

import pytest
from app.infrastructure.database.repositories import UserRepository
from app.infrastructure.database.session import get_test_session
from app.infrastructure.security import hash_password
from app.domain.entities.user import User
from app.domain.exceptions.auth import UserAlreadyExistsError, UserNotFoundError
from datetime import datetime


class TestUserRepository:
    """Tests du UserRepository."""

    def setup_method(self):
        """Réinitialise la base de test avant chaque test."""
        from app.infrastructure.database.session import reset_test_database
        reset_test_database()

    def test_create_user(self):
        """Création d'un utilisateur."""
        with get_test_session() as session:
            repo = UserRepository(session)
            user = User(
                id=None,
                username="admin",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
                is_admin=True,
            )
            created = repo.create(user)

            assert created.id is not None
            assert created.username == "admin"
            assert created.is_admin is True

    def test_create_duplicate_username_raises(self):
        """Création avec username existant lève une erreur."""
        with get_test_session() as session:
            repo = UserRepository(session)
            user1 = User(
                id=None,
                username="admin",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
            )
            repo.create(user1)

            user2 = User(
                id=None,
                username="admin",
                password_hash=hash_password("autrepassword"),
                created_at=datetime.now(),
            )
            with pytest.raises(UserAlreadyExistsError):
                repo.create(user2)

    def test_get_by_id(self):
        """Récupération par ID."""
        with get_test_session() as session:
            repo = UserRepository(session)
            user = User(
                id=None,
                username="testuser",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
            )
            created = repo.create(user)

            found = repo.get_by_id(created.id)
            assert found is not None
            assert found.id == created.id
            assert found.username == "testuser"

    def test_get_by_id_not_found(self):
        """Récupération par ID inexistant retourne None."""
        with get_test_session() as session:
            repo = UserRepository(session)
            found = repo.get_by_id(999)
            assert found is None

    def test_get_by_username(self):
        """Récupération par nom d'utilisateur."""
        with get_test_session() as session:
            repo = UserRepository(session)
            user = User(
                id=None,
                username="monuser",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
            )
            repo.create(user)

            found = repo.get_by_username("monuser")
            assert found is not None
            assert found.username == "monuser"

    def test_get_by_username_not_found(self):
        """Récupération par username inexistant retourne None."""
        with get_test_session() as session:
            repo = UserRepository(session)
            found = repo.get_by_username("inexistant")
            assert found is None

    def test_exists_by_username(self):
        """Vérification existence par username."""
        with get_test_session() as session:
            repo = UserRepository(session)
            user = User(
                id=None,
                username="existant",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
            )
            repo.create(user)

            assert repo.exists_by_username("existant") is True
            assert repo.exists_by_username("inexistant") is False

    def test_get_admin_user(self):
        """Récupération de l'admin."""
        with get_test_session() as session:
            repo = UserRepository(session)

            # Aucun admin au début
            assert repo.get_admin_user() is None

            # Créer un admin
            user = User(
                id=None,
                username="admin",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
                is_admin=True,
            )
            repo.create(user)

            admin = repo.get_admin_user()
            assert admin is not None
            assert admin.username == "admin"
            assert admin.is_admin is True

    def test_update_user(self):
        """Mise à jour d'un utilisateur."""
        with get_test_session() as session:
            repo = UserRepository(session)
            user = User(
                id=None,
                username="original",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
            )
            created = repo.create(user)

            # Modifier (créer nouvelle instance car frozen=True)
            updated_user = User(
                id=created.id,
                username="modifie",
                password_hash=created.password_hash,
                created_at=created.created_at,
                is_admin=created.is_admin,
            )
            updated = repo.update(updated_user)

            assert updated.username == "modifie"
            assert updated.id == created.id

    def test_update_nonexistent_raises(self):
        """Mise à jour d'utilisateur inexistant lève une erreur."""
        with get_test_session() as session:
            repo = UserRepository(session)
            user = User(
                id=999,
                username="ghost",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
            )
            with pytest.raises(UserNotFoundError):
                repo.update(user)

    def test_delete_user(self):
        """Suppression d'un utilisateur."""
        with get_test_session() as session:
            repo = UserRepository(session)
            user = User(
                id=None,
                username="asupprimer",
                password_hash=hash_password("password123"),
                created_at=datetime.now(),
            )
            created = repo.create(user)

            result = repo.delete(created.id)
            assert result is True

            # Vérifier que supprimé
            assert repo.get_by_id(created.id) is None

    def test_delete_nonexistent_returns_false(self):
        """Suppression d'inexistant retourne False."""
        with get_test_session() as session:
            repo = UserRepository(session)
            result = repo.delete(999)
            assert result is False

    def test_count_users(self):
        """Comptage des utilisateurs."""
        with get_test_session() as session:
            repo = UserRepository(session)
            assert repo.count() == 0

            for i in range(3):
                user = User(
                    id=None,
                    username=f"user{i}",
                    password_hash=hash_password("password123"),
                    created_at=datetime.now(),
                )
                repo.create(user)

            assert repo.count() == 3