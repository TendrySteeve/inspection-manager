"""Repository pour l'accès aux données des utilisateurs."""

from sqlalchemy.orm import Session
from sqlalchemy import select
from app.infrastructure.database.models import UserModel
from app.domain.entities.user import User
from app.domain.exceptions.auth import UserNotFoundError, UserAlreadyExistsError


class UserRepository:
    """Repository pour les opérations de persistance des utilisateurs.

    Encapsule les requêtes SQLAlchemy et la conversion entre modèles ORM et entités domaine.
    """

    def __init__(self, session: Session):
        self._session = session

    def _to_entity(self, model: UserModel) -> User:
        """Convertit un modèle ORM en entité domaine."""
        return User(
            id=model.id,
            username=model.username,
            password_hash=model.password_hash,
            created_at=model.created_at,
            is_admin=model.is_admin,
        )

    def _to_model(self, entity: User) -> UserModel:
        """Convertit une entité domaine en modèle ORM (pour création)."""
        return UserModel(
            username=entity.username,
            password_hash=entity.password_hash,
            is_admin=entity.is_admin,
        )

    def get_by_id(self, user_id: int) -> User | None:
        """Récupère un utilisateur par son ID."""
        model = self._session.get(UserModel, user_id)
        return self._to_entity(model) if model else None

    def get_by_username(self, username: str) -> User | None:
        """Récupère un utilisateur par son nom d'utilisateur."""
        stmt = select(UserModel).where(UserModel.username == username)
        model = self._session.execute(stmt).scalar_one_or_none()
        return self._to_entity(model) if model else None

    def exists_by_username(self, username: str) -> bool:
        """Vérifie si un nom d'utilisateur existe déjà."""
        stmt = select(UserModel.id).where(UserModel.username == username)
        return self._session.execute(stmt).scalar_one_or_none() is not None

    def get_admin_user(self) -> User | None:
        """Récupère le premier utilisateur administrateur (pour détection première installation)."""
        stmt = select(UserModel).where(UserModel.is_admin.is_(True)).limit(1)
        model = self._session.execute(stmt).scalar_one_or_none()
        return self._to_entity(model) if model else None

    def create(self, user: User) -> User:
        """Crée un nouvel utilisateur.

        Args:
            user: Entité utilisateur à créer (id doit être None).

        Returns:
            L'entité utilisateur avec son ID assigné.

        Raises:
            UserAlreadyExistsError: Si le nom d'utilisateur existe déjà.
        """
        if self.exists_by_username(user.username):
            raise UserAlreadyExistsError(f"L'utilisateur '{user.username}' existe déjà")

        model = self._to_model(user)
        self._session.add(model)
        self._session.flush()  # Assigne l'ID
        return self._to_entity(model)

    def update(self, user: User) -> User:
        """Met à jour un utilisateur existant.

        Args:
            user: Entité utilisateur avec ID valide.

        Returns:
            L'entité mise à jour.

        Raises:
            UserNotFoundError: Si l'utilisateur n'existe pas.
        """
        if user.id is None:
            raise ValueError("Impossible de mettre à jour un utilisateur sans ID")

        model = self._session.get(UserModel, user.id)
        if model is None:
            raise UserNotFoundError(f"Utilisateur ID {user.id} introuvable")

        model.username = user.username
        model.password_hash = user.password_hash
        model.is_admin = user.is_admin
        self._session.flush()
        return self._to_entity(model)

    def delete(self, user_id: int) -> bool:
        """Supprime un utilisateur.

        Args:
            user_id: ID de l'utilisateur à supprimer.

        Returns:
            True si supprimé, False si non trouvé.
        """
        model = self._session.get(UserModel, user_id)
        if model is None:
            return False
        self._session.delete(model)
        self._session.flush()
        return True

    def count(self) -> int:
        """Retourne le nombre total d'utilisateurs."""
        stmt = select(UserModel.id)
        return len(self._session.execute(stmt).all())
