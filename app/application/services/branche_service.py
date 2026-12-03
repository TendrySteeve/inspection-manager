"""Service de gestion des branches."""

from contextlib import contextmanager
from typing import Callable, ContextManager
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_session as default_get_session
from app.application.dto.branche_dto import (
    BrancheCreateRequest,
    BrancheUpdateRequest,
    BrancheResponse,
    BrancheListResponse,
)
from app.domain.exceptions.branche import (
    BrancheNotFoundError,
    BrancheAlreadyExistsError,
    InvalidBrancheNameError,
)
from app.infrastructure.database.repositories import BrancheRepository
from app.domain.entities.branche import Branche
from datetime import datetime


# Type pour une fabrique de session (context manager)
SessionFactory = Callable[[], ContextManager[Session]]


def validate_branche_nom(nom: str) -> None:
    """Valide le nom d'une branche.

    Args:
        nom: Nom à valider.

    Raises:
        InvalidBrancheNameError: Si le nom ne respecte pas les règles.
    """
    if not nom or not nom.strip():
        raise InvalidBrancheNameError("Le nom de la branche ne peut pas être vide")
    nom = nom.strip()
    if len(nom) < 2:
        raise InvalidBrancheNameError("Le nom de la branche doit contenir au moins 2 caractères")
    if len(nom) > 100:
        raise InvalidBrancheNameError("Le nom de la branche ne peut pas dépasser 100 caractères")


class BrancheService:
    """Service métier pour la gestion des branches.

    Responsabilités :
    - Création, consultation, modification des branches
    - Validation des règles métier
    - Transformation des erreurs techniques en erreurs métier
    """

    def __init__(self, session_factory: SessionFactory | None = None):
        self._session_factory = session_factory or default_get_session

    def create_branche(self, request: BrancheCreateRequest) -> BrancheResponse:
        """Crée une nouvelle branche.

        Args:
            request: Données de création (nom).

        Returns:
            Réponse avec la branche créée.

        Raises:
            InvalidBrancheNameError: Si le nom est invalide.
            BrancheAlreadyExistsError: Si le nom existe déjà.
        """
        validate_branche_nom(request.nom)

        with self._session_factory() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=None,
                nom=request.nom.strip(),
                created_at=datetime.now(),
            )
            created = repo.create(branche)
            return self._to_response(created)

    def get_branche(self, branche_id: int) -> BrancheResponse | None:
        """Récupère une branche par son ID.

        Args:
            branche_id: ID de la branche.

        Returns:
            Réponse avec la branche ou None si non trouvée.
        """
        with self._session_factory() as session:
            repo = BrancheRepository(session)
            branche = repo.get_by_id(branche_id)
            return self._to_response(branche) if branche else None

    def get_branche_by_nom(self, nom: str) -> BrancheResponse | None:
        """Récupère une branche par son nom.

        Args:
            nom: Nom de la branche.

        Returns:
            Réponse avec la branche ou None si non trouvée.
        """
        with self._session_factory() as session:
            repo = BrancheRepository(session)
            branche = repo.get_by_nom(nom)
            return self._to_response(branche) if branche else None

    def list_branches(self) -> BrancheListResponse:
        """Récupère la liste de toutes les branches.

        Returns:
            Réponse avec la liste des branches et le total.
        """
        with self._session_factory() as session:
            repo = BrancheRepository(session)
            branches = repo.get_all()
            return BrancheListResponse(
                branches=[self._to_response(b) for b in branches],
                total=len(branches),
            )

    def update_branche(self, request: BrancheUpdateRequest) -> BrancheResponse:
        """Met à jour une branche existante.

        Args:
            request: Données de modification (id, nom).

        Returns:
            Réponse avec la branche mise à jour.

        Raises:
            InvalidBrancheNameError: Si le nom est invalide.
            BrancheNotFoundError: Si la branche n'existe pas.
            BrancheAlreadyExistsError: Si le nouveau nom existe déjà.
        """
        validate_branche_nom(request.nom)

        with self._session_factory() as session:
            repo = BrancheRepository(session)
            branche = Branche(
                id=request.id,
                nom=request.nom.strip(),
                created_at=datetime.now(),  # Sera ignoré, la date de création ne change pas
            )
            updated = repo.update(branche)
            return self._to_response(updated)

    def delete_branche(self, branche_id: int) -> bool:
        """Supprime une branche.

        Args:
            branche_id: ID de la branche à supprimer.

        Returns:
            True si supprimée, False si non trouvée.

        Note:
            La suppression peut échouer si des machines sont rattachées
            (contrainte de clé étrangère en base).
        """
        with self._session_factory() as session:
            repo = BrancheRepository(session)
            return repo.delete(branche_id)

    def _to_response(self, branche: Branche) -> BrancheResponse:
        """Convertit une entité domaine en DTO de réponse."""
        return BrancheResponse(
            id=branche.id,
            nom=branche.nom,
            created_at=branche.created_at,
        )