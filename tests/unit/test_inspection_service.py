"""Tests unitaires du service d'inspections."""

import pytest
from contextlib import contextmanager
from datetime import date, time, datetime
from sqlalchemy.orm import Session

from app.application.services.inspection_service import InspectionService, validate_inspection_request
from app.application.services.branche_service import BrancheService
from app.application.services.machine_service import MachineService
from app.application.dto.inspection_dto import (
    AnomalieDTO,
    InspectionCreateRequest,
    InspectionUpdateRequest,
)
from app.application.dto.branche_dto import BrancheCreateRequest
from app.application.dto.machine_dto import MachineCreateRequest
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
from app.infrastructure.database.session import get_test_session_factory, reset_test_database


@contextmanager
def shared_session_context(session: Session):
    """Context manager qui rend la session sans commit/rollback à la sortie."""
    try:
        yield session
    except Exception:
        session.rollback()
        raise


class TestInspectionService:
    """Tests du InspectionService."""

    def setup_method(self):
        """Réinitialise la base et crée une session partagée pour le test."""
        reset_test_database()
        self._shared_session = get_test_session_factory()()
        self._session_factory = lambda: shared_session_context(self._shared_session)

        self.inspection_service = InspectionService(session_factory=self._session_factory)
        self.branche_service = BrancheService(session_factory=self._session_factory)
        self.machine_service = MachineService(session_factory=self._session_factory)

        # Créer branche et machine pour les tests
        self.branche = self.branche_service.create_branche(BrancheCreateRequest(nom="Production"))
        self.machine = self.machine_service.create_machine(
            MachineCreateRequest(nom="Tour CNC", branche_id=self.branche.id)
        )

    def teardown_method(self):
        """Ferme la session partagée."""
        self._shared_session.close()

    def _create_request(self, **kwargs) -> InspectionCreateRequest:
        """Helper pour créer une requête de création."""
        defaults = {
            "date_inspection": date(2024, 1, 15),
            "heure_inspection": time(10, 30),
            "branche_id": self.branche.id,
            "machine_id": self.machine.id,
            "anomalies": [],
        }
        defaults.update(kwargs)
        return InspectionCreateRequest(**defaults)

    def _create_update_request(self, inspection_id: int, **kwargs) -> InspectionUpdateRequest:
        """Helper pour créer une requête de modification."""
        defaults = {
            "id": inspection_id,
            "date_inspection": date(2024, 1, 15),
            "heure_inspection": time(10, 30),
            "branche_id": self.branche.id,
            "machine_id": self.machine.id,
            "anomalies": [],
        }
        defaults.update(kwargs)
        return InspectionUpdateRequest(**defaults)

    # --- Tests de validation ---

    def test_validate_valid_request(self):
        """Requête valide passe la validation."""
        request = self._create_request(
            anomalies=[AnomalieDTO(description="Test", criticite="Majeur")]
        )
        validate_inspection_request(request)  # Ne doit pas lever d'erreur

    def test_validate_empty_anomalies_ok(self):
        """Requête sans anomalies est valide."""
        request = self._create_request(anomalies=[])
        validate_inspection_request(request)

    def test_validate_missing_date_raises(self):
        """Date manquante lève une erreur."""
        request = self._create_request(date_inspection=None)  # type: ignore
        with pytest.raises(InvalidInspectionDateError, match="date d'inspection"):
            validate_inspection_request(request)

    def test_validate_missing_heure_raises(self):
        """Heure manquante lève une erreur."""
        request = self._create_request(heure_inspection=None)  # type: ignore
        with pytest.raises(InvalidInspectionDateError, match="heure d'inspection"):
            validate_inspection_request(request)

    def test_validate_invalid_temps_estime_raises(self):
        """Temps estimé invalide lève une erreur."""
        with pytest.raises(InvalidTempsEstimeError):
            self._create_request(temps_estime_minutes=-1)
        with pytest.raises(InvalidTempsEstimeError):
            self._create_request(temps_estime_minutes=10000)

    def test_validate_empty_anomalie_description_raises(self):
        """Description anomalie vide lève une erreur."""
        with pytest.raises(InvalidAnomalieDataError, match="ne peut pas être vide"):
            self._create_request(anomalies=[AnomalieDTO(description="", criticite="Mineur")])

    def test_validate_anomalie_description_too_long_raises(self):
        """Description trop longue lève une erreur."""
        with pytest.raises(InvalidAnomalieDataError, match="1000 caractères"):
            self._create_request(anomalies=[AnomalieDTO(description="a" * 1001, criticite="Mineur")])

    def test_validate_invalid_criticite_raises(self):
        """Criticité invalide lève une erreur."""
        with pytest.raises(InvalidCriticiteError):
            self._create_request(anomalies=[AnomalieDTO(description="Test", criticite="Invalide")])

    def test_validate_commentaire_too_long_raises(self):
        """Commentaire trop long lève une erreur."""
        with pytest.raises(InvalidInspectionDataError, match="2000 caractères"):
            self._create_request(commentaire="a" * 2001)

    # --- Tests de création ---

    def test_create_inspection_success(self):
        """Création inspection réussie."""
        request = self._create_request(
            temps_estime_minutes=60,
            commentaire="Inspection de routine",
            anomalies=[AnomalieDTO(description="Fuite", criticite="Majeur")]
        )
        response = self.inspection_service.create_inspection(request)

        assert response.id is not None
        assert response.date_inspection == date(2024, 1, 15)
        assert response.heure_inspection == time(10, 30)
        assert response.branche_id == self.branche.id
        assert response.branche_nom == "Production"
        assert response.machine_id == self.machine.id
        assert response.machine_nom == "Tour CNC"
        assert response.temps_estime_minutes == 60
        assert response.commentaire == "Inspection de routine"
        assert len(response.anomalies) == 1
        assert response.anomalies[0].description == "Fuite"
        assert response.anomalies[0].criticite == "Majeur"

    def test_create_inspection_without_anomalies(self):
        """Création sans anomalies."""
        request = self._create_request()
        response = self.inspection_service.create_inspection(request)

        assert response.id is not None
        assert len(response.anomalies) == 0

    def test_create_inspection_multiple_anomalies(self):
        """Création avec plusieurs anomalies."""
        request = self._create_request(anomalies=[
            AnomalieDTO(description="Fuite", criticite="Critique"),
            AnomalieDTO(description="Bruit", criticite="Mineur"),
            AnomalieDTO(description="Usure", criticite="Majeur"),
        ])
        response = self.inspection_service.create_inspection(request)

        assert len(response.anomalies) == 3
        assert {a.criticite for a in response.anomalies} == {"Critique", "Mineur", "Majeur"}

    def test_create_invalid_branche_raises(self):
        """Branche invalide lève une erreur."""
        request = self._create_request(branche_id=999)
        with pytest.raises(BrancheNotFoundError):
            self.inspection_service.create_inspection(request)

    def test_create_invalid_machine_raises(self):
        """Machine invalide lève une erreur."""
        request = self._create_request(machine_id=999)
        with pytest.raises(MachineNotFoundError):
            self.inspection_service.create_inspection(request)

    def test_create_machine_branche_mismatch_raises(self):
        """Machine n'appartenant pas à la branche lève une erreur."""
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Maintenance"))
        machine2 = self.machine_service.create_machine(
            MachineCreateRequest(nom="Presse", branche_id=branche2.id)
        )

        request = self._create_request(machine_id=machine2.id, branche_id=self.branche.id)
        with pytest.raises(MachineBrancheMismatchError):
            self.inspection_service.create_inspection(request)

    def test_create_duplicate_machine_datetime_raises(self):
        """Doublon machine + date/heure lève une erreur."""
        request = self._create_request()
        self.inspection_service.create_inspection(request)

        with pytest.raises(InspectionAlreadyExistsError):
            self.inspection_service.create_inspection(request)

    # --- Tests de consultation ---

    def test_get_inspection_by_id(self):
        """Récupération par ID."""
        request = self._create_request(
            anomalies=[AnomalieDTO(description="Test", criticite="Critique")]
        )
        created = self.inspection_service.create_inspection(request)

        response = self.inspection_service.get_inspection(created.id)
        assert response is not None
        assert response.id == created.id
        assert len(response.anomalies) == 1
        assert response.anomalies[0].criticite == "Critique"

    def test_get_inspection_not_found(self):
        """ID inexistant retourne None."""
        response = self.inspection_service.get_inspection(999)
        assert response is None

    def test_list_inspections(self):
        """Liste des inspections."""
        # Au début, liste vide
        response = self.inspection_service.list_inspections()
        assert response.total == 0
        assert response.inspections == []

        # Ajouter des inspections
        for i in range(3):
            req = self._create_request(date_inspection=date(2024, 1, i+1))
            self.inspection_service.create_inspection(req)

        response = self.inspection_service.list_inspections()
        assert response.total == 3
        assert len(response.inspections) == 3
        # Ordre décroissant par date
        assert [i.date_inspection for i in response.inspections] == [
            date(2024, 1, 3), date(2024, 1, 2), date(2024, 1, 1)
        ]

    def test_list_inspections_by_machine(self):
        """Liste par machine."""
        machine2 = self.machine_service.create_machine(
            MachineCreateRequest(nom="Presse", branche_id=self.branche.id)
        )

        self.inspection_service.create_inspection(self._create_request(machine_id=self.machine.id, date_inspection=date(2024, 1, 1)))
        self.inspection_service.create_inspection(self._create_request(machine_id=self.machine.id, date_inspection=date(2024, 1, 2)))
        self.inspection_service.create_inspection(self._create_request(machine_id=machine2.id, date_inspection=date(2024, 1, 3)))

        response = self.inspection_service.get_inspections_by_machine(self.machine.id)
        assert response.total == 2
        assert [i.date_inspection for i in response.inspections] == [
            date(2024, 1, 2), date(2024, 1, 1)
        ]

    def test_list_inspections_by_branche(self):
        """Liste par branche."""
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Maintenance"))
        machine2 = self.machine_service.create_machine(
            MachineCreateRequest(nom="Presse", branche_id=branche2.id)
        )

        self.inspection_service.create_inspection(self._create_request(machine_id=self.machine.id, branche_id=self.branche.id))
        self.inspection_service.create_inspection(self._create_request(machine_id=machine2.id, branche_id=branche2.id))

        response = self.inspection_service.list_inspections(branche_id=self.branche.id)
        assert response.total == 1

    def test_list_inspections_by_date_range(self):
        """Liste par période."""
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 1)))
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 15)))
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 2, 1)))

        response = self.inspection_service.list_inspections(
            date_debut=date(2024, 1, 1),
            date_fin=date(2024, 1, 31)
        )
        assert response.total == 2

    def test_list_inspections_by_criticite(self):
        """Liste filtrée par criticité."""
        # Inspection avec anomalie Critique
        self.inspection_service.create_inspection(self._create_request(
            date_inspection=date(2024, 1, 1),
            anomalies=[AnomalieDTO(description="A1", criticite="Critique")]
        ))
        # Inspection avec anomalie Mineur
        self.inspection_service.create_inspection(self._create_request(
            date_inspection=date(2024, 1, 2),
            anomalies=[AnomalieDTO(description="A2", criticite="Mineur")]
        ))
        # Inspection sans anomalie
        self.inspection_service.create_inspection(self._create_request(
            date_inspection=date(2024, 1, 3)
        ))

        response = self.inspection_service.list_inspections(criticite="Critique")
        assert response.total == 1
        assert response.inspections[0].has_critique_anomalies is True

    def test_list_inspections_pagination(self):
        """Pagination."""
        for i in range(10):
            self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, i+1)))

        response = self.inspection_service.list_inspections(page=1, page_size=3)
        assert response.total == 10
        assert len(response.inspections) == 3
        assert response.total_pages == 4
        assert response.has_next is True
        assert response.has_prev is False

        response = self.inspection_service.list_inspections(page=2, page_size=3)
        assert len(response.inspections) == 3
        assert response.has_prev is True

    def test_list_inspections_combined_filters(self):
        """Filtres combinés."""
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Maintenance"))
        machine2 = self.machine_service.create_machine(
            MachineCreateRequest(nom="Presse", branche_id=branche2.id)
        )

        self.inspection_service.create_inspection(self._create_request(
            machine_id=self.machine.id, branche_id=self.branche.id, date_inspection=date(2024, 1, 1)
        ))
        self.inspection_service.create_inspection(self._create_request(
            machine_id=machine2.id, branche_id=branche2.id, date_inspection=date(2024, 1, 1)
        ))

        # Filtre branche + date
        response = self.inspection_service.list_inspections(
            branche_id=self.branche.id,
            date_debut=date(2024, 1, 1)
        )
        assert response.total == 1
        assert response.inspections[0].branche_id == self.branche.id

    # --- Tests de modification ---

    def test_update_inspection_success(self):
        """Modification réussie."""
        created = self.inspection_service.create_inspection(self._create_request(
            anomalies=[AnomalieDTO(description="Original", criticite="Mineur")]
        ))

        update_request = self._create_update_request(created.id,
            date_inspection=date(2024, 1, 20),
            heure_inspection=time(14, 0),
            temps_estime_minutes=120,
            commentaire="Modifié",
            anomalies=[AnomalieDTO(description="Nouveau", criticite="Critique")]
        )
        response = self.inspection_service.update_inspection(update_request)

        assert response.id == created.id
        assert response.date_inspection == date(2024, 1, 20)
        assert response.heure_inspection == time(14, 0)
        assert response.temps_estime_minutes == 120
        assert response.commentaire == "Modifié"
        assert len(response.anomalies) == 1
        assert response.anomalies[0].description == "Nouveau"
        assert response.anomalies[0].criticite == "Critique"

    def test_update_inspection_move_branche_machine(self):
        """Déplacement inspection vers autre branche/machine."""
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Maintenance"))
        machine2 = self.machine_service.create_machine(
            MachineCreateRequest(nom="Presse", branche_id=branche2.id)
        )

        created = self.inspection_service.create_inspection(self._create_request())

        update_request = self._create_update_request(created.id,
            branche_id=branche2.id,
            machine_id=machine2.id
        )
        response = self.inspection_service.update_inspection(update_request)

        assert response.branche_id == branche2.id
        assert response.machine_id == machine2.id

    def test_update_nonexistent_raises(self):
        """Modification inexistante lève une erreur."""
        update_request = self._create_update_request(999)
        with pytest.raises(InspectionNotFoundError):
            self.inspection_service.update_inspection(update_request)

    def test_update_duplicate_datetime_raises(self):
        """Modification créant doublon lève une erreur."""
        i1 = self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 1)))
        i2 = self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 2)))

        update_request = self._create_update_request(i2.id, date_inspection=date(2024, 1, 1))
        with pytest.raises(InspectionAlreadyExistsError):
            self.inspection_service.update_inspection(update_request)

    def test_update_invalid_criticite_raises(self):
        """Modification avec criticité invalide lève une erreur."""
        created = self.inspection_service.create_inspection(self._create_request())
        with pytest.raises(InvalidCriticiteError):
            self._create_update_request(created.id,
                anomalies=[AnomalieDTO(description="Test", criticite="Invalide")]
            )

    # --- Tests de suppression ---

    def test_delete_inspection_success(self):
        """Suppression réussie."""
        created = self.inspection_service.create_inspection(self._create_request(
            anomalies=[AnomalieDTO(description="Test", criticite="Critique")]
        ))

        result = self.inspection_service.delete_inspection(created.id)
        assert result is True

        assert self.inspection_service.get_inspection(created.id) is None

    def test_delete_nonexistent_returns_false(self):
        """Suppression inexistante retourne False."""
        result = self.inspection_service.delete_inspection(999)
        assert result is False

    # --- Tests gestion anomalies individuelles ---

    def test_add_anomalie(self):
        """Ajout anomalie à inspection existante."""
        created = self.inspection_service.create_inspection(self._create_request())

        anomalie_dto = AnomalieDTO(description="Nouvelle anomalie", criticite="Majeur")
        response = self.inspection_service.add_anomalie(created.id, anomalie_dto)

        assert response.id is not None
        assert response.description == "Nouvelle anomalie"
        assert response.criticite == "Majeur"

        # Vérifier qu'elle est bien attachée
        inspection = self.inspection_service.get_inspection(created.id)
        assert len(inspection.anomalies) == 1

    def test_update_anomalie(self):
        """Modification anomalie."""
        created = self.inspection_service.create_inspection(self._create_request(
            anomalies=[AnomalieDTO(description="Original", criticite="Mineur")]
        ))
        anomalie_id = created.anomalies[0].id

        response = self.inspection_service.update_anomalie(anomalie_id, "Modifié", "Critique")
        assert response.description == "Modifié"
        assert response.criticite == "Critique"

    def test_delete_anomalie(self):
        """Suppression anomalie."""
        created = self.inspection_service.create_inspection(self._create_request(
            anomalies=[AnomalieDTO(description="À supprimer", criticite="Mineur")]
        ))
        anomalie_id = created.anomalies[0].id

        result = self.inspection_service.delete_anomalie(anomalie_id)
        assert result is True

        inspection = self.inspection_service.get_inspection(created.id)
        assert len(inspection.anomalies) == 0

    # --- Tests statistiques ---

    def test_count_inspections(self):
        """Comptage total."""
        assert self.inspection_service.count_inspections() == 0
        self.inspection_service.create_inspection(self._create_request())
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 2)))
        assert self.inspection_service.count_inspections() == 2

    def test_count_inspections_by_branche(self):
        """Comptage par branche."""
        assert self.inspection_service.count_inspections_by_branche(self.branche.id) == 0
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 1)))
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 2)))
        assert self.inspection_service.count_inspections_by_branche(self.branche.id) == 2

    def test_count_inspections_by_machine(self):
        """Comptage par machine."""
        assert self.inspection_service.count_inspections_by_machine(self.machine.id) == 0
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 1)))
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 2)))
        assert self.inspection_service.count_inspections_by_machine(self.machine.id) == 2

    def test_get_anomalies_stats(self):
        """Statistiques anomalies par criticité."""
        self.inspection_service.create_inspection(self._create_request(
            date_inspection=date(2024, 1, 1),
            anomalies=[AnomalieDTO(description="A1", criticite="Critique")]
        ))
        self.inspection_service.create_inspection(self._create_request(
            date_inspection=date(2024, 1, 2),
            anomalies=[
                AnomalieDTO(description="A2", criticite="Majeur"),
                AnomalieDTO(description="A3", criticite="Majeur"),
            ]
        ))
        self.inspection_service.create_inspection(self._create_request(
            date_inspection=date(2024, 1, 3),
            anomalies=[AnomalieDTO(description="A4", criticite="Mineur")]
        ))

        stats = self.inspection_service.get_anomalies_stats()
        assert stats.get("Critique", 0) == 1
        assert stats.get("Majeur", 0) == 2
        assert stats.get("Mineur", 0) == 1

    def test_get_inspections_stats_by_branche(self):
        """Stats inspections par branche."""
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 1)))
        self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 2)))

        stats = self.inspection_service.get_inspections_stats_by_branche()
        assert stats.get("Production", 0) == 2

    def test_get_top_machines_by_anomalies(self):
        """Top machines par anomalies."""
        machine2 = self.machine_service.create_machine(
            MachineCreateRequest(nom="Presse", branche_id=self.branche.id)
        )

        # Machine 1: 2 anomalies
        self.inspection_service.create_inspection(self._create_request(
            machine_id=self.machine.id,
            anomalies=[
                AnomalieDTO(description="A1", criticite="Critique"),
                AnomalieDTO(description="A2", criticite="Mineur"),
            ]
        ))
        # Machine 2: 1 anomalie
        self.inspection_service.create_inspection(self._create_request(
            machine_id=machine2.id,
            anomalies=[AnomalieDTO(description="A3", criticite="Majeur")]
        ))

        top = self.inspection_service.get_top_machines_by_anomalies(limit=5)
        assert len(top) == 2
        assert top[0]["machine"] == "Tour CNC"
        assert top[0]["anomalies"] == 2
        assert top[1]["machine"] == "Presse"
        assert top[1]["anomalies"] == 1

    # --- Tests propriétés DTO ---

    def test_inspection_response_properties(self):
        """Propriétés calculées de InspectionResponse."""
        created = self.inspection_service.create_inspection(self._create_request(
            date_inspection=date(2024, 1, 1),
            temps_estime_minutes=90,
            anomalies=[
                AnomalieDTO(description="A1", criticite="Mineur"),
                AnomalieDTO(description="A2", criticite="Critique"),
            ]
        ))

        assert created.temps_estime_formatted == "1 h 30 min"
        assert created.has_critique_anomalies is True
        assert created.max_criticite == "Critique"

        # Sans anomalies
        created2 = self.inspection_service.create_inspection(self._create_request(date_inspection=date(2024, 1, 2)))
        assert created2.has_critique_anomalies is False
        assert created2.max_criticite == "Information"