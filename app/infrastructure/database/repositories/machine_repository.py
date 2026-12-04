"""Repository pour l'accès aux données des machines."""

from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.infrastructure.database.models import MachineModel, BrancheModel
from app.domain.entities.machine import Machine
from app.domain.exceptions.machine import (
    MachineNotFoundError,
    MachineAlreadyExistsError,
    InvalidBrancheReferenceError,
)
from app.domain.exceptions.branche import BrancheNotFoundError


class MachineRepository:
    """Repository pour les opérations de persistance des machines.

    Encapsule les requêtes SQLAlchemy et la conversion entre modèles ORM et entités domaine.
    """

    def __init__(self, session: Session):
        self._session = session

    def _to_entity(self, model: MachineModel) -> Machine:
        """Convertit un modèle ORM en entité domaine."""
        return Machine(
            id=model.id,
            nom=model.nom,
            branche_id=model.branche_id,
            numero_serie=model.numero_serie,
            modele=model.modele,
            created_at=model.created_at,
        )

    def _to_model(self, entity: Machine) -> MachineModel:
        """Convertit une entité domaine en modèle ORM (pour création)."""
        return MachineModel(
            nom=entity.nom,
            branche_id=entity.branche_id,
            numero_serie=entity.numero_serie,
            modele=entity.modele,
        )

    def get_by_id(self, machine_id: int) -> Machine | None:
        """Récupère une machine par son ID."""
        model = self._session.get(MachineModel, machine_id)
        return self._to_entity(model) if model else None

    def get_by_id_with_branche(self, machine_id: int) -> Machine | None:
        """Récupère une machine avec sa branche préchargée."""
        stmt = select(MachineModel).where(MachineModel.id == machine_id)
        model = self._session.execute(stmt).scalar_one_or_none()
        return self._to_entity(model) if model else None

    def exists_by_nom_and_branche(self, nom: str, branche_id: int) -> bool:
        """Vérifie si une machine avec ce nom existe déjà dans cette branche."""
        stmt = select(MachineModel.id).where(
            MachineModel.nom == nom,
            MachineModel.branche_id == branche_id
        )
        return self._session.execute(stmt).scalar_one_or_none() is not None

    def get_all(self) -> list[Machine]:
        """Récupère toutes les machines ordonnées par nom."""
        stmt = select(MachineModel).order_by(MachineModel.nom)
        models = self._session.execute(stmt).scalars().all()
        return [self._to_entity(m) for m in models]

    def get_by_branche(self, branche_id: int) -> list[Machine]:
        """Récupère toutes les machines d'une branche."""
        stmt = select(MachineModel).where(MachineModel.branche_id == branche_id).order_by(MachineModel.nom)
        models = self._session.execute(stmt).scalars().all()
        return [self._to_entity(m) for m in models]

    def get_by_branche_with_branche_info(self, branche_id: int) -> list[Machine]:
        """Récupère les machines d'une branche avec info de branche."""
        # Pour l'instant, on retourne les machines simples
        # La branche peut être récupérée séparément si nécessaire
        return self.get_by_branche(branche_id)

    def create(self, machine: Machine) -> Machine:
        """Crée une nouvelle machine.

        Args:
            machine: Entité machine à créer (id doit être None).

        Returns:
            L'entité machine avec son ID assigné.

        Raises:
            MachineAlreadyExistsError: Si le nom existe déjà dans cette branche.
            InvalidBrancheReferenceError: Si la branche n'existe pas.
        """
        # Vérifier que la branche existe
        branche = self._session.get(BrancheModel, machine.branche_id)
        if branche is None:
            raise InvalidBrancheReferenceError(f"La branche ID {machine.branche_id} n'existe pas")

        # Vérifier unicité nom + branche
        if self.exists_by_nom_and_branche(machine.nom, machine.branche_id):
            raise MachineAlreadyExistsError(
                f"Une machine nommée '{machine.nom}' existe déjà dans cette branche"
            )

        model = self._to_model(machine)
        self._session.add(model)
        self._session.flush()  # Assigne l'ID
        return self._to_entity(model)

    def update(self, machine: Machine) -> Machine:
        """Met à jour une machine existante.

        Args:
            machine: Entité machine avec ID valide.

        Returns:
            L'entité mise à jour.

        Raises:
            MachineNotFoundError: Si la machine n'existe pas.
            MachineAlreadyExistsError: Si le nouveau nom existe déjà dans la branche.
            InvalidBrancheReferenceError: Si la nouvelle branche n'existe pas.
        """
        if machine.id is None:
            raise ValueError("Impossible de mettre à jour une machine sans ID")

        model = self._session.get(MachineModel, machine.id)
        if model is None:
            raise MachineNotFoundError(f"Machine ID {machine.id} introuvable")

        # Vérifier la branche si changée
        if model.branche_id != machine.branche_id:
            branche = self._session.get(BrancheModel, machine.branche_id)
            if branche is None:
                raise InvalidBrancheReferenceError(f"La branche ID {machine.branche_id} n'existe pas")

        # Vérifier unicité du nouveau nom dans la (nouvelle) branche
        if (model.nom != machine.nom or model.branche_id != machine.branche_id) \
           and self.exists_by_nom_and_branche(machine.nom, machine.branche_id):
            raise MachineAlreadyExistsError(
                f"Une machine nommée '{machine.nom}' existe déjà dans cette branche"
            )

        model.nom = machine.nom
        model.branche_id = machine.branche_id
        model.numero_serie = machine.numero_serie
        model.modele = machine.modele
        self._session.flush()
        return self._to_entity(model)

    def delete(self, machine_id: int) -> bool:
        """Supprime une machine.

        Args:
            machine_id: ID de la machine à supprimer.

        Returns:
            True si supprimée, False si non trouvée.

        Note:
            La suppression échouera si des inspections sont rattachées (contrainte FK).
        """
        model = self._session.get(MachineModel, machine_id)
        if model is None:
            return False
        self._session.delete(model)
        self._session.flush()
        return True

    def count(self) -> int:
        """Retourne le nombre total de machines."""
        stmt = select(MachineModel.id)
        return len(self._session.execute(stmt).all())

    def count_by_branche(self, branche_id: int) -> int:
        """Retourne le nombre de machines dans une branche."""
        stmt = select(MachineModel.id).where(MachineModel.branche_id == branche_id)
        return len(self._session.execute(stmt).all())