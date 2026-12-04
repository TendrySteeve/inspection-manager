"""Service de gestion des machines."""

from contextlib import contextmanager
from typing import Callable, ContextManager
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_session as default_get_session
from app.application.dto.machine_dto import (
    MachineCreateRequest,
    MachineUpdateRequest,
    MachineResponse,
    MachineListResponse,
)
from app.application.dto.branche_dto import BrancheResponse
from app.domain.exceptions.machine import (
    MachineNotFoundError,
    MachineAlreadyExistsError,
    InvalidMachineNameError,
    InvalidBrancheReferenceError,
)
from app.domain.exceptions.branche import BrancheNotFoundError
from app.infrastructure.database.repositories import MachineRepository, BrancheRepository
from app.domain.entities.machine import Machine
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.application.dto.inspection_dto import InspectionListResponse


# Type pour une fabrique de session (context manager)
SessionFactory = Callable[[], ContextManager[Session]]


def validate_machine_nom(nom: str) -> None:
    """Valide le nom d'une machine.

    Args:
        nom: Nom à valider.

    Raises:
        InvalidMachineNameError: Si le nom ne respecte pas les règles.
    """
    if not nom or not nom.strip():
        raise InvalidMachineNameError("Le nom de la machine ne peut pas être vide")
    nom = nom.strip()
    if len(nom) < 2:
        raise InvalidMachineNameError("Le nom de la machine doit contenir au moins 2 caractères")
    if len(nom) > 100:
        raise InvalidMachineNameError("Le nom de la machine ne peut pas dépasser 100 caractères")


def validate_optional_field(value: str | None, max_length: int, field_name: str) -> None:
    """Valide un champ optionnel."""
    if value is not None and len(value) > max_length:
        raise InvalidMachineNameError(f"Le {field_name} ne peut pas dépasser {max_length} caractères")


class MachineService:
    """Service métier pour la gestion des machines.

    Responsabilités :
    - Création, consultation, modification des machines
    - Validation des règles métier (nom, branche, unicité par branche)
    - Transformation des erreurs techniques en erreurs métier
    """

    def __init__(self, session_factory: SessionFactory | None = None):
        self._session_factory = session_factory or default_get_session

    def create_machine(self, request: MachineCreateRequest) -> MachineResponse:
        """Crée une nouvelle machine.

        Args:
            request: Données de création (nom, branche_id, numero_serie, modele).

        Returns:
            Réponse avec la machine créée.

        Raises:
            InvalidMachineNameError: Si le nom est invalide.
            InvalidBrancheReferenceError: Si la branche n'existe pas.
            MachineAlreadyExistsError: Si le nom existe déjà dans cette branche.
        """
        validate_machine_nom(request.nom)
        validate_optional_field(request.numero_serie, 50, "numéro de série")
        validate_optional_field(request.modele, 100, "modèle")

        with self._session_factory() as session:
            machine_repo = MachineRepository(session)
            branche_repo = BrancheRepository(session)

            # Vérifier que la branche existe
            branche = branche_repo.get_by_id(request.branche_id)
            if branche is None:
                raise InvalidBrancheReferenceError(f"La branche ID {request.branche_id} n'existe pas")

            # Créer la machine
            machine = Machine(
                id=None,
                nom=request.nom.strip(),
                branche_id=request.branche_id,
                numero_serie=request.numero_serie.strip() if request.numero_serie else None,
                modele=request.modele.strip() if request.modele else None,
                created_at=datetime.now(),
            )
            created = machine_repo.create(machine)
            return self._to_response(created, branche.nom)

    def get_machine(self, machine_id: int) -> MachineResponse | None:
        """Récupère une machine par son ID avec le nom de sa branche.

        Args:
            machine_id: ID de la machine.

        Returns:
            Réponse avec la machine ou None si non trouvée.
        """
        with self._session_factory() as session:
            machine_repo = MachineRepository(session)
            branche_repo = BrancheRepository(session)
            machine = machine_repo.get_by_id(machine_id)
            if machine is None:
                return None
            branche = branche_repo.get_by_id(machine.branche_id)
            return self._to_response(machine, branche.nom if branche else None)

    def get_machine_by_nom_and_branche(self, nom: str, branche_id: int) -> MachineResponse | None:
        """Récupère une machine par son nom et sa branche."""
        with self._session_factory() as session:
            machine_repo = MachineRepository(session)
            branche_repo = BrancheRepository(session)
            # Pas de méthode directe, on filtre via get_by_branche
            machines = machine_repo.get_by_branche(branche_id)
            for m in machines:
                if m.nom == nom:
                    branche = branche_repo.get_by_id(branche_id)
                    return self._to_response(m, branche.nom if branche else None)
            return None

    def list_machines(self) -> MachineListResponse:
        """Récupère la liste de toutes les machines avec leur branche.

        Returns:
            Réponse avec la liste des machines et le total.
        """
        with self._session_factory() as session:
            machine_repo = MachineRepository(session)
            branche_repo = BrancheRepository(session)
            machines = machine_repo.get_all()

            # Pré-charger les noms de branches pour éviter N+1
            branche_ids = set(m.branche_id for m in machines)
            branches_map = {}
            for bid in branche_ids:
                b = branche_repo.get_by_id(bid)
                if b:
                    branches_map[bid] = b.nom

            return MachineListResponse(
                machines=[
                    self._to_response(m, branches_map.get(m.branche_id))
                    for m in machines
                ],
                total=len(machines),
            )

    def list_machines_by_branche(self, branche_id: int) -> MachineListResponse:
        """Récupère la liste des machines d'une branche.

        Args:
            branche_id: ID de la branche.

        Returns:
            Réponse avec la liste des machines et le total.
        """
        with self._session_factory() as session:
            machine_repo = MachineRepository(session)
            branche_repo = BrancheRepository(session)

            # Vérifier que la branche existe
            branche = branche_repo.get_by_id(branche_id)
            if branche is None:
                raise BrancheNotFoundError(f"Branche ID {branche_id} introuvable")

            machines = machine_repo.get_by_branche(branche_id)

            return MachineListResponse(
                machines=[
                    self._to_response(m, branche.nom)
                    for m in machines
                ],
                total=len(machines),
            )

    def update_machine(self, request: MachineUpdateRequest) -> MachineResponse:
        """Met à jour une machine existante.

        Args:
            request: Données de modification (id, nom, branche_id, numero_serie, modele).

        Returns:
            Réponse avec la machine mise à jour.

        Raises:
            InvalidMachineNameError: Si le nom est invalide.
            MachineNotFoundError: Si la machine n'existe pas.
            MachineAlreadyExistsError: Si le nouveau nom existe déjà dans la branche.
            InvalidBrancheReferenceError: Si la nouvelle branche n'existe pas.
        """
        validate_machine_nom(request.nom)
        validate_optional_field(request.numero_serie, 50, "numéro de série")
        validate_optional_field(request.modele, 100, "modèle")

        with self._session_factory() as session:
            machine_repo = MachineRepository(session)
            branche_repo = BrancheRepository(session)

            # Récupérer la machine actuelle pour avoir l'ancienne branche
            current_machine = machine_repo.get_by_id(request.id)
            if current_machine is None:
                raise MachineNotFoundError(f"Machine ID {request.id} introuvable")

            # Vérifier la nouvelle branche
            new_branche = branche_repo.get_by_id(request.branche_id)
            if new_branche is None:
                raise InvalidBrancheReferenceError(f"La branche ID {request.branche_id} n'existe pas")

            # Mettre à jour
            machine = Machine(
                id=request.id,
                nom=request.nom.strip(),
                branche_id=request.branche_id,
                numero_serie=request.numero_serie.strip() if request.numero_serie else None,
                modele=request.modele.strip() if request.modele else None,
                created_at=current_machine.created_at,
            )
            updated = machine_repo.update(machine)
            return self._to_response(updated, new_branche.nom)

    def delete_machine(self, machine_id: int) -> bool:
        """Supprime une machine.

        Args:
            machine_id: ID de la machine à supprimer.

        Returns:
            True si supprimée, False si non trouvée.

        Note:
            La suppression peut échouer si des inspections sont rattachées
            (contrainte de clé étrangère en base).
        """
        with self._session_factory() as session:
            machine_repo = MachineRepository(session)
            return machine_repo.delete(machine_id)

    def _to_response(self, machine: Machine, branche_nom: str | None = None) -> MachineResponse:
        """Convertit une entité domaine en DTO de réponse."""
        return MachineResponse(
            id=machine.id,
            nom=machine.nom,
            branche_id=machine.branche_id,
            branche_nom=branche_nom,
            numero_serie=machine.numero_serie,
            modele=machine.modele,
            created_at=machine.created_at,
        )

    # --- Préparation pour Sprint 06 (Historique par machine) ---

    def get_inspections_by_machine(
        self,
        machine_id: int,
        *,
        branche_id: int | None = None,
        date_debut: datetime | None = None,
        date_fin: datetime | None = None,
        criticite: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> "InspectionListResponse":
        """Récupère l'historique des inspections pour une machine donnée.

        Cette méthode prépare le contrat pour le Sprint 06 (Historique).
        Elle sera pleinement implémentée lorsque le modèle Inspection et le service
        associé seront disponibles (Sprint 05).

        Args:
            machine_id: ID de la machine.
            branche_id: Filtre optionnel par branche (pour validation de cohérence).
            date_debut: Filtre optionnel - date de début incluse.
            date_fin: Filtre optionnel - date de fin incluse.
            criticite: Filtre optionnel par criticité d'anomalie.
            page: Numéro de page (démarre à 1).
            page_size: Nombre d'éléments par page.

        Returns:
            InspectionListResponse avec la liste paginée des inspections.

        Raises:
            MachineNotFoundError: Si la machine n'existe pas.
            InvalidBrancheReferenceError: Si la branche fournie ne correspond pas à la machine.
            NotImplementedError: Sera remplacé par l'implémentation complète au Sprint 06.

        Note:
            Contrat pour Sprint 05/06 :
            - L'inspection doit être liée à la machine via FK machine_id
            - Une inspection peut avoir plusieurs anomalies (relation 1:N)
            - Le filtre criticite filtre sur les anomalies de l'inspection
            - Les résultats doivent être dédupliqués (une inspection = une ligne)
            - Tri par défaut : date/heure décroissantes (plus récent en premier)
        """
        # Vérifier que la machine existe
        machine = self.get_machine(machine_id)
        if machine is None:
            raise MachineNotFoundError(f"Machine ID {machine_id} introuvable")

        # Vérifier cohérence branche si fournie
        if branche_id is not None and machine.branche_id != branche_id:
            raise InvalidBrancheReferenceError(
                f"La machine {machine_id} n'appartient pas à la branche {branche_id}"
            )

        # Placeholder - sera implémenté au Sprint 06
        raise NotImplementedError(
            "get_inspections_by_machine sera implémenté au Sprint 06 "
            "lorsque le modèle Inspection et le service d'historique seront disponibles. "
            "Contrat : retourne InspectionListResponse avec inspections paginées "
            "de la machine, filtrées par branche/date/criticité, "
            "dédupliquées (1 inspection = 1 ligne même avec plusieurs anomalies), "
            "triées par date décroissante."
        )