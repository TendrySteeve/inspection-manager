"""Modèle ORM pour la table users."""

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.infrastructure.database.base import Base


class UserModel(Base):
    """Modèle SQLAlchemy pour la persistance des utilisateurs.

    Table: users
    - id: clé primaire auto-incrémentée
    - username: identifiant unique, indexé pour recherche rapide
    - password_hash: hash bcrypt du mot de passe (longueur max 255 pour bcrypt)
    - created_at: horodatage de création (géré par la base)
    - is_admin: booléen, seul rôle prévu (toujours True pour l'instant)
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    is_admin = Column(Boolean, nullable=False, default=True)

    def __repr__(self) -> str:
        return f"<UserModel(id={self.id}, username='{self.username}', is_admin={self.is_admin})>"
