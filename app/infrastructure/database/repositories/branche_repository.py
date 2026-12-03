"""Repository pour l'accès aux données des branches."""

from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.infrastructure.database.models import BrancheModel
from app.domain.entities.branche import Branche
from app.domain.exceptions.branche import (
    BrancheNotFoundError,
    BrancheAlreadyExistsError,
)


class BrancheRepository:
    """Repository pour les opérations de persistance des branches.

    Encapsule les requêtes SQLAlchemy et la conversion entre modèles ORM et entités domaine.
    """

    def __init__(self, session: Session):
        self._session = session

    def _to_entity(self, model: BrancheModel) -> Branche:
        """Convertit un modèle ORM en entité domaine."""
        return Branche(
            id=model.id,
            nom=model.nom,
            created_at=model.created_at,
        )

    def _to_model(self, entity: Branche) -> BrancheModel:
        """Convertit une entité domaine en modèle ORM (pour création)."""
        return BrancheModel(
            nom=entity.nom,
        )

    def get_by_id(self, branche_id: int) -> Branche | None:
        """Récupère une branche par son ID."""
        model = self._session.get(BrancheModel, branche_id)
        return self._to_entity(model) if model else None

    def get_by_nom(self, nom: str) -> Branche | None:
        """Récupère une branche par son nom."""
        stmt = select(BrancheModel).where(BrancheModel.nom == nom)
        model = self._session.execute(stmt).scalar_one_or_none()
        return self._to_entity(model) if model else None

    def exists_by_nom(self, nom: str) -> bool:
        """Vérifie si une branche avec ce nom existe déjà."""
        stmt = select(BrancheModel.id).where(BrancheModel.nom == nom)
        return self._session.execute(stmt).scalar_one_or_none() is not None

    def get_all(self) -> list[Branche]:
        """Récupère toutes les branches ordonnées par nom."""
        stmt = select(BrancheModel).order_by(BrancheModel.nom)
        models = self._session.execute(stmt).scalars().all()
        return [self._to_entity(m) for m in models]

    def create(self, branche: Branche) -> Branche:
        """Crée une nouvelle branche.

        Args:
            branche: Entité branche à créer (id doit être None).

        Returns:
            L'entité branche avec son ID assigné.

        Raises:
            BrancheAlreadyExistsError: Si le nom existe déjà.
        """
        if self.exists_by_nom(branche.nom):
            raise BrancheAlreadyExistsError(f"La branche '{branche.nom}' existe déjà")

        model = self._to_model(branche)
        self._session.add(model)
        self._session.flush()  # Assigne l'ID
        return self._to_entity(model)

    def update(self, branche: Branche) -> Branche:
        """Met à jour une branche existante.

        Args:
            branche: Entité branche avec ID valide.

        Returns:
            L'entité mise à jour.

        Raises:
            BrancheNotFoundError: Si la branche n'existe pas.
            BrancheAlreadyExistsError: Si le nouveau nom existe déjà.
        """
        if branche.id is None:
            raise ValueError("Impossible de mettre à jour une branche sans ID")

        model = self._session.get(BrancheModel, branche.id)
        if model is None:
            raise BrancheNotFoundError(f"Branche ID {branche.id} introuvable")

        # Vérifier unicité du nouveau nom (si changé)
        if model.nom != branche.nom and self.exists_by_nom(branche.nom):
            raise BrancheAlreadyExistsError(f"La branche '{branche.nom}' existe déjà")

        model.nom = branche.nom
        self._session.flush()
        return self._to_entity(model)

    def delete(self, branche_id: int) -> bool:
        """Supprime une branche.

        Args:
            branche_id: ID de la branche à supprimer.

        Returns:
            True si supprimé, False si non trouvée.

        Note:
            La suppression échouera si des machines sont rattachées (contrainte FK).
        """
        model = self._session.get(BrancheModel, branche_id)
        if model is None:
            return False
        self._session.delete(model)
        self._session.flush()
        return True

    def count(self) -> int:
        """Retourne le nombre total de branches."""
        stmt = select(BrancheModel.id)
        return len(self._session.execute(stmt).all())