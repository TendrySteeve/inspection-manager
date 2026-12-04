"""Repository pour les inspections et anomalies."""

from contextlib import contextmanager
from datetime import date, time, datetime
from typing import Optional, List
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_, and_

from app.infrastructure.database.models import InspectionModel, AnomalieModel, MachineModel, BrancheModel
from app.domain.entities.inspection import Inspection, CriticiteLevel
from app.domain.entities.anomalie import Anomalie
from app.domain.exceptions.inspection import (
    InspectionNotFoundError,
    InspectionAlreadyExistsError,
    InvalidCriticiteError,
)
from app.domain.exceptions.machine import InvalidBrancheReferenceError
from app.domain.exceptions.branche import BrancheNotFoundError


@contextmanager
def session_scope(session_factory):
    """Context manager pour gérer une session avec commit/rollback automatique."""
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


class InspectionRepository:
    """Repository pour l'accès aux données des inspections."""

    def __init__(self, session: Session):
        self.session = session

    def _to_entity(self, model: InspectionModel) -> Inspection:
        """Convertit un modèle ORM en entité domaine."""
        anomalies = ()
        # Attacher les anomalies si chargées (via joinedload)
        if hasattr(model, 'anomalies') and model.anomalies is not None:
            anomalies = tuple(self._to_anomalie_entity(a) for a in model.anomalies)

        return Inspection(
            id=model.id,
            date_inspection=model.date_inspection,
            heure_inspection=model.heure_inspection,
            branche_id=model.branche_id,
            machine_id=model.machine_id,
            temps_estime_minutes=model.temps_estime_minutes,
            commentaire=model.commentaire,
            created_at=model.created_at,
            anomalies=anomalies,
        )

    def _to_anomalie_entity(self, model: AnomalieModel) -> Anomalie:
        """Convertit un modèle ORM anomalie en entité domaine."""
        return Anomalie(
            id=model.id,
            inspection_id=model.inspection_id,
            description=model.description,
            criticite=model.criticite,
            created_at=model.created_at,
        )

    def create(self, inspection: Inspection) -> Inspection:
        """Crée une nouvelle inspection.

        Args:
            inspection: Entité Inspection à créer.

        Returns:
            L'entité créée avec son ID.

        Raises:
            InspectionAlreadyExistsError: Si une inspection existe déjà pour cette machine à cette date/heure.
            InvalidBrancheReferenceError: Si la branche n'existe pas.
            MachineBrancheMismatchError: Si la machine n'appartient pas à la branche.
        """
        # Vérifier que la branche existe
        branche = self.session.get(BrancheModel, inspection.branche_id)
        if not branche:
            from app.domain.exceptions.inspection import MachineBrancheMismatchError
            raise InvalidBrancheReferenceError(f"Branche ID {inspection.branche_id} introuvable")

        # Vérifier que la machine existe et appartient à la branche
        machine = self.session.get(MachineModel, inspection.machine_id)
        if not machine:
            raise InvalidBrancheReferenceError(f"Machine ID {inspection.machine_id} introuvable")
        if machine.branche_id != inspection.branche_id:
            from app.domain.exceptions.inspection import MachineBrancheMismatchError
            raise MachineBrancheMismatchError(
                f"La machine {inspection.machine_id} n'appartient pas à la branche {inspection.branche_id}"
            )

        # Vérifier l'unicité machine + date + heure
        existing = self.session.query(InspectionModel).filter(
            InspectionModel.machine_id == inspection.machine_id,
            InspectionModel.date_inspection == inspection.date_inspection,
            InspectionModel.heure_inspection == inspection.heure_inspection,
        ).first()
        if existing:
            raise InspectionAlreadyExistsError(
                f"Une inspection existe déjà pour cette machine le {inspection.date_inspection} à {inspection.heure_inspection}"
            )

        model = InspectionModel(
            date_inspection=inspection.date_inspection,
            heure_inspection=inspection.heure_inspection,
            branche_id=inspection.branche_id,
            machine_id=inspection.machine_id,
            temps_estime_minutes=inspection.temps_estime_minutes,
            commentaire=inspection.commentaire,
        )
        self.session.add(model)
        self.session.flush()
        return self._to_entity(model)

    def create_with_anomalies(self, inspection: Inspection, anomalies: List[Anomalie]) -> Inspection:
        """Crée une inspection avec ses anomalies en une transaction atomique.

        Args:
            inspection: Entité Inspection à créer.
            anomalies: Liste des anomalies à associer.

        Returns:
            L'entité inspection créée avec ses anomalies.

        Raises:
            InspectionAlreadyExistsError: Si doublon machine/date/heure.
            InvalidBrancheReferenceError: Si branche invalide.
            MachineBrancheMismatchError: Si machine n'appartient pas à la branche.
            InvalidCriticiteError: Si une criticité est invalide.
        """
        # Valider les criticités
        for a in anomalies:
            if not CriticiteLevel.is_valid(a.criticite):
                raise InvalidCriticiteError(f"Criticité invalide : {a.criticite}")

        # Créer l'inspection
        created_inspection = self.create(inspection)

        # Créer les anomalies
        for anomalie in anomalies:
            anomalie_model = AnomalieModel(
                inspection_id=created_inspection.id,
                description=anomalie.description_stripped,
                criticite=anomalie.criticite,
            )
            self.session.add(anomalie_model)

        self.session.flush()

        # Recharger l'inspection avec les anomalies
        return self.get_by_id_with_anomalies(created_inspection.id)

    def get_by_id(self, inspection_id: int) -> Optional[Inspection]:
        """Récupère une inspection par son ID avec ses anomalies."""
        model = self.session.query(InspectionModel).options(
            joinedload(InspectionModel.anomalies)
        ).filter(InspectionModel.id == inspection_id).first()
        if model is None:
            return None
        return self._to_entity(model)

    def get_by_id_with_anomalies(self, inspection_id: int) -> Optional[Inspection]:
        """Alias pour get_by_id (charge les anomalies par défaut avec joinedload)."""
        return self.get_by_id(inspection_id)

    def get_all(self) -> List[Inspection]:
        """Récupère toutes les inspections (sans les anomalies pour performance)."""
        models = self.session.query(InspectionModel).order_by(
            InspectionModel.date_inspection.desc(),
            InspectionModel.heure_inspection.desc(),
        ).all()
        return [self._to_entity(m) for m in models]

    def get_all_with_anomalies(self) -> List[Inspection]:
        """Récupère toutes les inspections avec leurs anomalies."""
        models = self.session.query(InspectionModel).options(
            joinedload(InspectionModel.anomalies)
        ).order_by(
            InspectionModel.date_inspection.desc(),
            InspectionModel.heure_inspection.desc(),
        ).all()
        return [self._to_entity(m) for m in models]

    def get_by_machine(self, machine_id: int) -> List[Inspection]:
        """Récupère les inspections d'une machine."""
        models = self.session.query(InspectionModel).filter(
            InspectionModel.machine_id == machine_id
        ).order_by(
            InspectionModel.date_inspection.desc(),
            InspectionModel.heure_inspection.desc(),
        ).all()
        return [self._to_entity(m) for m in models]

    def get_by_branche(self, branche_id: int) -> List[Inspection]:
        """Récupère les inspections d'une branche."""
        models = self.session.query(InspectionModel).filter(
            InspectionModel.branche_id == branche_id
        ).order_by(
            InspectionModel.date_inspection.desc(),
            InspectionModel.heure_inspection.desc(),
        ).all()
        return [self._to_entity(m) for m in models]

    def search(
        self,
        *,
        machine_id: Optional[int] = None,
        branche_id: Optional[int] = None,
        date_debut: Optional[date] = None,
        date_fin: Optional[date] = None,
        criticite: Optional[str] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[List[Inspection], int]:
        """Recherche d'inspections avec filtres et pagination.

        Args:
            machine_id: Filtrer par machine.
            branche_id: Filtrer par branche.
            date_debut: Date de début incluse.
            date_fin: Date de fin incluse.
            criticite: Filtrer par criticité d'anomalie (recherche dans anomalies liées).
            page: Numéro de page (1-indexed).
            page_size: Taille de page.

        Returns:
            Tuple (liste inspections, total count).
        """
        query = self.session.query(InspectionModel).options(
            joinedload(InspectionModel.anomalies)
        )

        if machine_id is not None:
            query = query.filter(InspectionModel.machine_id == machine_id)

        if branche_id is not None:
            query = query.filter(InspectionModel.branche_id == branche_id)

        if date_debut is not None:
            query = query.filter(InspectionModel.date_inspection >= date_debut)

        if date_fin is not None:
            query = query.filter(InspectionModel.date_inspection <= date_fin)

        if criticite is not None:
            # Filtrer les inspections qui ont au moins une anomalie de cette criticité
            query = query.join(InspectionModel.anomalies).filter(
                AnomalieModel.criticite == criticite
            ).distinct()

        # Compter le total avant pagination
        total = query.count()

        # Pagination
        offset = (page - 1) * page_size
        models = query.order_by(
            InspectionModel.date_inspection.desc(),
            InspectionModel.heure_inspection.desc(),
        ).offset(offset).limit(page_size).all()

        return [self._to_entity(m) for m in models], total

    def update(self, inspection: Inspection) -> Inspection:
        """Met à jour une inspection existante.

        Args:
            inspection: Entité avec ID et nouvelles valeurs.

        Returns:
            L'entité mise à jour.

        Raises:
            InspectionNotFoundError: Si l'inspection n'existe pas.
            InspectionAlreadyExistsError: Si le nouveau couple machine/date/heure existe déjà.
            MachineBrancheMismatchError: Si la machine n'appartient pas à la branche.
        """
        model = self.session.get(InspectionModel, inspection.id)
        if model is None:
            raise InspectionNotFoundError(f"Inspection ID {inspection.id} introuvable")

        # Vérifier la branche
        branche = self.session.get(BrancheModel, inspection.branche_id)
        if not branche:
            raise InvalidBrancheReferenceError(f"Branche ID {inspection.branche_id} introuvable")

        # Vérifier la machine et sa branche
        machine = self.session.get(MachineModel, inspection.machine_id)
        if not machine:
            raise InvalidBrancheReferenceError(f"Machine ID {inspection.machine_id} introuvable")
        if machine.branche_id != inspection.branche_id:
            from app.domain.exceptions.inspection import MachineBrancheMismatchError
            raise MachineBrancheMismatchError(
                f"La machine {inspection.machine_id} n'appartient pas à la branche {inspection.branche_id}"
            )

        # Vérifier l'unicité (sauf pour elle-même)
        existing = self.session.query(InspectionModel).filter(
            InspectionModel.machine_id == inspection.machine_id,
            InspectionModel.date_inspection == inspection.date_inspection,
            InspectionModel.heure_inspection == inspection.heure_inspection,
            InspectionModel.id != inspection.id,
        ).first()
        if existing:
            raise InspectionAlreadyExistsError(
                f"Une inspection existe déjà pour cette machine le {inspection.date_inspection} à {inspection.heure_inspection}"
            )

        # Mettre à jour
        model.date_inspection = inspection.date_inspection
        model.heure_inspection = inspection.heure_inspection
        model.branche_id = inspection.branche_id
        model.machine_id = inspection.machine_id
        model.temps_estime_minutes = inspection.temps_estime_minutes
        model.commentaire = inspection.commentaire

        self.session.flush()
        return self._to_entity(model)

    def update_with_anomalies(
        self,
        inspection: Inspection,
        anomalies: List[Anomalie],
    ) -> Inspection:
        """Met à jour une inspection et ses anomalies (remplace toutes les anomalies).

        Args:
            inspection: Entité inspection à mettre à jour.
            anomalies: Nouvelles anomalies (remplace les existantes).

        Returns:
            L'entité inspection mise à jour.

        Raises:
            InspectionNotFoundError: Si l'inspection n'existe pas.
            InvalidCriticiteError: Si une criticité est invalide.
        """
        # Valider les criticités
        for a in anomalies:
            if not CriticiteLevel.is_valid(a.criticite):
                raise InvalidCriticiteError(f"Criticité invalide : {a.criticite}")

        # Mettre à jour l'inspection
        updated = self.update(inspection)

        # Supprimer les anciennes anomalies
        self.session.query(AnomalieModel).filter(
            AnomalieModel.inspection_id == updated.id
        ).delete()

        # Ajouter les nouvelles anomalies
        for anomalie in anomalies:
            anomalie_model = AnomalieModel(
                inspection_id=updated.id,
                description=anomalie.description_stripped,
                criticite=anomalie.criticite,
            )
            self.session.add(anomalie_model)

        self.session.flush()
        # Recharger l'inspection avec les nouvelles anomalies
        return self.get_by_id_with_anomalies(updated.id)

    def delete(self, inspection_id: int) -> bool:
        """Supprime une inspection et ses anomalies (cascade).

        Args:
            inspection_id: ID de l'inspection à supprimer.

        Returns:
            True si supprimée, False si non trouvée.
        """
        model = self.session.get(InspectionModel, inspection_id)
        if model is None:
            return False
        self.session.delete(model)
        self.session.flush()
        return True

    def count(self) -> int:
        """Compte le total des inspections."""
        return self.session.query(func.count(InspectionModel.id)).scalar() or 0

    def count_by_machine(self, machine_id: int) -> int:
        """Compte les inspections d'une machine."""
        return self.session.query(func.count(InspectionModel.id)).filter(
            InspectionModel.machine_id == machine_id
        ).scalar() or 0

    def count_by_branche(self, branche_id: int) -> int:
        """Compte les inspections d'une branche."""
        return self.session.query(func.count(InspectionModel.id)).filter(
            InspectionModel.branche_id == branche_id
        ).scalar() or 0

    def get_anomalies_by_inspection(self, inspection_id: int) -> List[Anomalie]:
        """Récupère les anomalies d'une inspection."""
        models = self.session.query(AnomalieModel).filter(
            AnomalieModel.inspection_id == inspection_id
        ).order_by(AnomalieModel.id).all()
        return [self._to_anomalie_entity(m) for m in models]

    def create_anomalie(self, anomalie: Anomalie) -> Anomalie:
        """Crée une anomalie pour une inspection existante."""
        if not CriticiteLevel.is_valid(anomalie.criticite):
            raise InvalidCriticiteError(f"Criticité invalide : {anomalie.criticite}")

        # Vérifier que l'inspection existe
        inspection = self.session.get(InspectionModel, anomalie.inspection_id)
        if not inspection:
            raise InspectionNotFoundError(f"Inspection ID {anomalie.inspection_id} introuvable")

        model = AnomalieModel(
            inspection_id=anomalie.inspection_id,
            description=anomalie.description_stripped,
            criticite=anomalie.criticite,
        )
        self.session.add(model)
        self.session.flush()
        return self._to_anomalie_entity(model)

    def update_anomalie(self, anomalie: Anomalie) -> Anomalie:
        """Met à jour une anomalie."""
        if not CriticiteLevel.is_valid(anomalie.criticite):
            raise InvalidCriticiteError(f"Criticité invalide : {anomalie.criticite}")

        model = self.session.get(AnomalieModel, anomalie.id)
        if model is None:
            raise AnomalieNotFoundError(f"Anomalie ID {anomalie.id} introuvable")

        model.description = anomalie.description_stripped
        model.criticite = anomalie.criticite
        self.session.flush()
        return self._to_anomalie_entity(model)

    def delete_anomalie(self, anomalie_id: int) -> bool:
        """Supprime une anomalie."""
        model = self.session.get(AnomalieModel, anomalie_id)
        if model is None:
            return False
        self.session.delete(model)
        self.session.flush()
        return True