"""Service de gestion des inspections et anomalies."""

from contextlib import contextmanager
from typing import Callable, ContextManager, Optional, List
from sqlalchemy.orm import Session
from datetime import date, time, datetime

from app.infrastructure.database.session import get_session as default_get_session
from app.application.services import BrancheService, MachineService
from app.application.dto.inspection_dto import (
    AnomalieDTO,
    InspectionCreateRequest,
    InspectionUpdateRequest,
    AnomalieResponse,
    InspectionResponse,
    InspectionListResponse,
)
from app.application.dto.branche_dto import BrancheResponse
from app.application.dto.machine_dto import MachineResponse
from app.domain.exceptions.inspection import (
    InspectionNotFoundError,
    InspectionAlreadyExistsError,
    InvalidInspectionDataError,
    InvalidInspectionDateError,
    InvalidTempsEstimeError,
    MachineBrancheMismatchError,
    AnomalieNotFoundError,
    InvalidAnomalieDataError,
    InvalidCriticiteError,
)
from app.domain.exceptions.branche import BrancheNotFoundError
from app.domain.exceptions.machine import MachineNotFoundError, InvalidBrancheReferenceError
from app.infrastructure.database.repositories import InspectionRepository, BrancheRepository, MachineRepository
from app.domain.entities.inspection import Inspection, CriticiteLevel
from app.domain.entities.anomalie import Anomalie


# Type pour une fabrique de session (context manager)
SessionFactory = Callable[[], ContextManager[Session]]


def validate_inspection_request(request: InspectionCreateRequest | InspectionUpdateRequest) -> None:
    """Valide une requête d'inspection (vérifications supplémentaires non faites par les DTOs).

    Args:
        request: Requête à valider.

    Raises:
        InvalidInspectionDateError: Si la date/heure est invalide.
    """
    # Valider la date et heure (requises mais pas de valeur par défaut dans DTO)
    if request.date_inspection is None:
        raise InvalidInspectionDateError("La date d'inspection est obligatoire")
    if request.heure_inspection is None:
        raise InvalidInspectionDateError("L'heure d'inspection est obligatoire")

    # Les autres validations (temps_estime, commentaire, anomalies) sont faites dans les DTOs


class InspectionService:
    """Service métier pour la gestion des inspections et anomalies.

    Responsabilités :
    - Création, consultation, modification, suppression des inspections
    - Gestion des anomalies (1 inspection = N anomalies)
    - Validation des règles métier (cohérence branche/machine, unicité date/heure par machine)
    - Transactions atomiques pour inspection + anomalies
    """

    def __init__(
        self,
        session_factory: SessionFactory | None = None,
        branche_service: BrancheService | None = None,
        machine_service: MachineService | None = None,
    ):
        self._session_factory = session_factory or default_get_session
        # Services pour validation croisée
        self._branche_service = branche_service
        self._machine_service = machine_service

    def _get_branche_service(self) -> BrancheService:
        if self._branche_service is None:
            return BrancheService(session_factory=self._session_factory)
        return self._branche_service

    def _get_machine_service(self) -> MachineService:
        if self._machine_service is None:
            return MachineService(session_factory=self._session_factory)
        return self._machine_service

    def create_inspection(self, request: InspectionCreateRequest) -> InspectionResponse:
        """Crée une nouvelle inspection avec ses anomalies.

        Args:
            request: Données de création (date, heure, branche, machine, anomalies, etc.).

        Returns:
            Réponse avec l'inspection créée et ses anomalies.

        Raises:
            InvalidInspectionDataError: Si les données sont invalides.
            BrancheNotFoundError: Si la branche n'existe pas.
            MachineNotFoundError: Si la machine n'existe pas.
            MachineBrancheMismatchError: Si la machine n'appartient pas à la branche.
            InspectionAlreadyExistsError: Si une inspection existe déjà pour cette machine à cette date/heure.
        """
        validate_inspection_request(request)

        with self._session_factory() as session:
            repo = InspectionRepository(session)

            # Vérifier la branche
            branche = self._get_branche_service().get_branche(request.branche_id)
            if branche is None:
                raise BrancheNotFoundError(f"Branche ID {request.branche_id} introuvable")

            # Vérifier la machine
            machine = self._get_machine_service().get_machine(request.machine_id)
            if machine is None:
                raise MachineNotFoundError(f"Machine ID {request.machine_id} introuvable")
            if machine.branche_id != request.branche_id:
                raise MachineBrancheMismatchError(
                    f"La machine {request.machine_id} n'appartient pas à la branche {request.branche_id}"
                )

            # Convertir anomalies DTO -> entités
            anomalies = [
                Anomalie(
                    id=None,
                    inspection_id=None,  # sera défini après création inspection
                    description=a.description_stripped,
                    criticite=a.criticite,
                    created_at=None,
                )
                for a in request.anomalies
            ]

            # Créer l'entité inspection
            inspection = Inspection(
                id=None,
                date_inspection=request.date_inspection,
                heure_inspection=request.heure_inspection,
                branche_id=request.branche_id,
                machine_id=request.machine_id,
                temps_estime_minutes=request.temps_estime_minutes,
                commentaire=request.commentaire,
                created_at=datetime.now(),
            )

            # Créer avec anomalies en transaction
            created = repo.create_with_anomalies(inspection, anomalies)
            return self._to_response(created, branche.nom, machine.nom)

    def get_inspection(self, inspection_id: int) -> InspectionResponse | None:
        """Récupère une inspection par son ID avec ses anomalies.

        Args:
            inspection_id: ID de l'inspection.

        Returns:
            Réponse avec l'inspection et ses anomalies, ou None si non trouvée.
        """
        with self._session_factory() as session:
            repo = InspectionRepository(session)
            inspection = repo.get_by_id_with_anomalies(inspection_id)
            if inspection is None:
                return None
            return self._to_response(inspection)

    def get_inspection_by_id(self, inspection_id: int) -> InspectionResponse | None:
        """Alias pour get_inspection."""
        return self.get_inspection(inspection_id)

    def list_inspections(
        self,
        *,
        machine_id: Optional[int] = None,
        branche_id: Optional[int] = None,
        date_debut: Optional[date] = None,
        date_fin: Optional[date] = None,
        criticite: Optional[str] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> InspectionListResponse:
        """Récupère la liste paginée des inspections avec filtres.

        Args:
            machine_id: Filtrer par machine.
            branche_id: Filtrer par branche.
            date_debut: Date de début incluse.
            date_fin: Date de fin incluse.
            criticite: Filtrer par criticité d'anomalie.
            page: Numéro de page (1-indexed).
            page_size: Taille de page.

        Returns:
            Réponse paginée avec inspections et total.
        """
        if page < 1:
            page = 1
        if page_size < 1 or page_size > 200:
            page_size = 50

        with self._session_factory() as session:
            repo = InspectionRepository(session)
            inspections, total = repo.search(
                machine_id=machine_id,
                branche_id=branche_id,
                date_debut=date_debut,
                date_fin=date_fin,
                criticite=criticite,
                page=page,
                page_size=page_size,
            )
            return InspectionListResponse(
                inspections=[self._to_response(i) for i in inspections],
                total=total,
                page=page,
                page_size=page_size,
            )

    def get_inspections_by_machine(
        self,
        machine_id: int,
        *,
        date_debut: Optional[date] = None,
        date_fin: Optional[date] = None,
        criticite: Optional[str] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> InspectionListResponse:
        """Récupère les inspections d'une machine (pour Sprint 06 - historique par machine)."""
        # Vérifier que la machine existe
        machine = self._get_machine_service().get_machine(machine_id)
        if machine is None:
            raise MachineNotFoundError(f"Machine ID {machine_id} introuvable")

        return self.list_inspections(
            machine_id=machine_id,
            date_debut=date_debut,
            date_fin=date_fin,
            criticite=criticite,
            page=page,
            page_size=page_size,
        )

    def update_inspection(self, request: InspectionUpdateRequest) -> InspectionResponse:
        """Met à jour une inspection et ses anomalies (remplace toutes les anomalies).

        Args:
            request: Données de modification (id, date, heure, branche, machine, anomalies, etc.).

        Returns:
            Réponse avec l'inspection mise à jour.

        Raises:
            InspectionNotFoundError: Si l'inspection n'existe pas.
            InvalidInspectionDataError: Si les données sont invalides.
            BrancheNotFoundError: Si la branche n'existe pas.
            MachineNotFoundError: Si la machine n'existe pas.
            MachineBrancheMismatchError: Si la machine n'appartient pas à la branche.
            InspectionAlreadyExistsError: Si le nouveau couple machine/date/heure existe déjà.
        """
        validate_inspection_request(request)

        with self._session_factory() as session:
            repo = InspectionRepository(session)

            # Vérifier l'inspection existante
            existing = repo.get_by_id(request.id)
            if existing is None:
                raise InspectionNotFoundError(f"Inspection ID {request.id} introuvable")

            # Vérifier la branche
            branche = self._get_branche_service().get_branche(request.branche_id)
            if branche is None:
                raise BrancheNotFoundError(f"Branche ID {request.branche_id} introuvable")

            # Vérifier la machine
            machine = self._get_machine_service().get_machine(request.machine_id)
            if machine is None:
                raise MachineNotFoundError(f"Machine ID {request.machine_id} introuvable")
            if machine.branche_id != request.branche_id:
                raise MachineBrancheMismatchError(
                    f"La machine {request.machine_id} n'appartient pas à la branche {request.branche_id}"
                )

            # Convertir anomalies
            anomalies = [
                Anomalie(
                    id=None,
                    inspection_id=request.id,
                    description=a.description_stripped,
                    criticite=a.criticite,
                    created_at=None,
                )
                for a in request.anomalies
            ]

            # Créer l'entité pour mise à jour
            inspection = Inspection(
                id=request.id,
                date_inspection=request.date_inspection,
                heure_inspection=request.heure_inspection,
                branche_id=request.branche_id,
                machine_id=request.machine_id,
                temps_estime_minutes=request.temps_estime_minutes,
                commentaire=request.commentaire,
                created_at=existing.created_at,
            )

            updated = repo.update_with_anomalies(inspection, anomalies)
            return self._to_response(updated, branche.nom, machine.nom)

    def delete_inspection(self, inspection_id: int) -> bool:
        """Supprime une inspection et ses anomalies.

        Args:
            inspection_id: ID de l'inspection à supprimer.

        Returns:
            True si supprimée, False si non trouvée.
        """
        with self._session_factory() as session:
            repo = InspectionRepository(session)
            return repo.delete(inspection_id)

    # --- Gestion des anomalies individuelles ---

    def add_anomalie(self, inspection_id: int, anomalie_dto: AnomalieDTO) -> AnomalieResponse:
        """Ajoute une anomalie à une inspection existante."""
        if not CriticiteLevel.is_valid(anomalie_dto.criticite):
            valid = ", ".join(CriticiteLevel.values())
            raise InvalidCriticiteError(f"Criticité invalide : {anomalie_dto.criticite}. Valeurs : {valid}")

        with self._session_factory() as session:
            repo = InspectionRepository(session)

            # Vérifier l'inspection
            inspection = repo.get_by_id(inspection_id)
            if inspection is None:
                raise InspectionNotFoundError(f"Inspection ID {inspection_id} introuvable")

            anomalie = Anomalie(
                id=None,
                inspection_id=inspection_id,
                description=anomalie_dto.description_stripped,
                criticite=anomalie_dto.criticite,
                created_at=datetime.now(),
            )
            created = repo.create_anomalie(anomalie)
            return self._to_anomalie_response(created)

    def update_anomalie(self, anomalie_id: int, description: str, criticite: str) -> AnomalieResponse:
        """Modifie une anomalie."""
        if not CriticiteLevel.is_valid(criticite):
            valid = ", ".join(CriticiteLevel.values())
            raise InvalidCriticiteError(f"Criticité invalide : {criticite}. Valeurs : {valid}")

        with self._session_factory() as session:
            repo = InspectionRepository(session)
            anomalie = Anomalie(
                id=anomalie_id,
                inspection_id=None,  # non utilisé pour la mise à jour
                description=description.strip(),
                criticite=criticite,
                created_at=None,
            )
            updated = repo.update_anomalie(anomalie)
            return self._to_anomalie_response(updated)

    def delete_anomalie(self, anomalie_id: int) -> bool:
        """Supprime une anomalie."""
        with self._session_factory() as session:
            repo = InspectionRepository(session)
            return repo.delete_anomalie(anomalie_id)

    # --- Statistiques pour dashboard (Sprint 07) ---

    def count_inspections(self) -> int:
        """Compte le total des inspections."""
        with self._session_factory() as session:
            repo = InspectionRepository(session)
            return repo.count()

    def count_inspections_by_branche(self, branche_id: int) -> int:
        """Compte les inspections d'une branche."""
        with self._session_factory() as session:
            repo = InspectionRepository(session)
            return repo.count_by_branche(branche_id)

    def count_inspections_by_machine(self, machine_id: int) -> int:
        """Compte les inspections d'une machine."""
        with self._session_factory() as session:
            repo = InspectionRepository(session)
            return repo.count_by_machine(machine_id)

    def get_anomalies_stats(self) -> dict:
        """Statistiques globales des anomalies par criticité."""
        from sqlalchemy import func
        from app.infrastructure.database.models import AnomalieModel
        with self._session_factory() as session:
            results = session.query(
                AnomalieModel.criticite,
                func.count(AnomalieModel.id)
            ).group_by(AnomalieModel.criticite).all()
            return {criticite: count for criticite, count in results}

    def get_inspections_stats_by_branche(self) -> dict:
        """Nombre d'inspections par branche."""
        from sqlalchemy import func
        from app.infrastructure.database.models import InspectionModel, BrancheModel
        with self._session_factory() as session:
            results = session.query(
                BrancheModel.nom,
                func.count(InspectionModel.id)
            ).join(InspectionModel, InspectionModel.branche_id == BrancheModel.id).group_by(
                BrancheModel.id, BrancheModel.nom
            ).all()
            return {nom: count for nom, count in results}

    def get_top_machines_by_anomalies(self, limit: int = 10) -> list:
        """Machines avec le plus d'anomalies."""
        from sqlalchemy import func
        from app.infrastructure.database.models import InspectionModel, AnomalieModel, MachineModel
        with self._session_factory() as session:
            results = session.query(
                MachineModel.nom,
                func.count(AnomalieModel.id).label('nb_anomalies')
            ).join(InspectionModel, InspectionModel.machine_id == MachineModel.id).join(
                AnomalieModel, AnomalieModel.inspection_id == InspectionModel.id
            ).group_by(MachineModel.id, MachineModel.nom).order_by(
                func.count(AnomalieModel.id).desc()
            ).limit(limit).all()
            return [{"machine": nom, "anomalies": count} for nom, count in results]

    # --- Conversion entité -> DTO ---

    def _to_response(
        self,
        inspection: Inspection,
        branche_nom: str | None = None,
        machine_nom: str | None = None,
    ) -> InspectionResponse:
        """Convertit une entité Inspection en DTO de réponse."""
        # Récupérer les anomalies si pas déjà chargées
        anomalies = []
        if hasattr(inspection, 'anomalies') and inspection.anomalies:
            anomalies = [
                AnomalieResponse(
                    id=a.id,
                    inspection_id=a.inspection_id,
                    description=a.description,
                    criticite=a.criticite,
                    created_at=a.created_at,
                )
                for a in inspection.anomalies
            ]

        return InspectionResponse(
            id=inspection.id,
            date_inspection=inspection.date_inspection,
            heure_inspection=inspection.heure_inspection,
            branche_id=inspection.branche_id,
            branche_nom=branche_nom,
            machine_id=inspection.machine_id,
            machine_nom=machine_nom,
            temps_estime_minutes=inspection.temps_estime_minutes,
            commentaire=inspection.commentaire,
            created_at=inspection.created_at,
            anomalies=anomalies,
        )

    def _to_anomalie_response(self, anomalie: Anomalie) -> AnomalieResponse:
        """Convertit une entité Anomalie en DTO de réponse."""
        return AnomalieResponse(
            id=anomalie.id,
            inspection_id=anomalie.inspection_id,
            description=anomalie.description,
            criticite=anomalie.criticite,
            created_at=anomalie.created_at,
        )