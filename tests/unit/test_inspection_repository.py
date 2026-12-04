"""Tests unitaires du repository inspections."""

import pytest
from datetime import date, time, datetime
from contextlib import contextmanager
from sqlalchemy.orm import Session

from app.infrastructure.database.repositories import InspectionRepository, BrancheRepository, MachineRepository
from app.infrastructure.database.session import get_test_session_factory, reset_test_database
from app.domain.entities.inspection import Inspection, CriticiteLevel
from app.domain.entities.anomalie import Anomalie
from app.domain.entities.branche import Branche
from app.domain.entities.machine import Machine
from app.domain.exceptions.inspection import (
    InspectionNotFoundError,
    InspectionAlreadyExistsError,
    InvalidCriticiteError,
    MachineBrancheMismatchError,
)
from app.domain.exceptions.branche import BrancheNotFoundError
from app.domain.exceptions.machine import InvalidBrancheReferenceError


@contextmanager
def shared_session_context(session: Session):
    """Context manager qui rend la session sans commit/rollback à la sortie."""
    try:
        yield session
    except Exception:
        session.rollback()
        raise


class TestInspectionRepository:
    """Tests du InspectionRepository."""

    def setup_method(self):
        """Réinitialise la base et crée une session partagée pour le test."""
        reset_test_database()
        self._shared_session = get_test_session_factory()()
        self._session_factory = lambda: shared_session_context(self._shared_session)
        self.repo = InspectionRepository(self._shared_session)

        # Créer branche et machine pour les tests
        branche_repo = BrancheRepository(self._shared_session)
        machine_repo = MachineRepository(self._shared_session)
        self.branche = branche_repo.create(Branche(id=None, nom="Production", created_at=datetime.now()))
        self.machine = machine_repo.create(Machine(
            id=None, nom="Tour CNC", branche_id=self.branche.id, created_at=datetime.now()
        ))

    def teardown_method(self):
        """Ferme la session partagée."""
        self._shared_session.close()

    def _create_inspection(self, **kwargs) -> Inspection:
        """Helper pour créer une inspection."""
        defaults = {
            "id": None,
            "date_inspection": date(2024, 1, 15),
            "heure_inspection": time(10, 30),
            "branche_id": self.branche.id,
            "machine_id": self.machine.id,
            "created_at": datetime.now(),
        }
        defaults.update(kwargs)
        return Inspection(**defaults)

    def _create_anomalie(self, inspection_id: int | None = None, **kwargs) -> Anomalie:
        """Helper pour créer une anomalie."""
        defaults = {
            "id": None,
            "inspection_id": inspection_id,
            "description": "Test anomalie",
            "criticite": "Mineur",
            "created_at": datetime.now(),
        }
        defaults.update(kwargs)
        return Anomalie(**defaults)

    # --- Tests de création ---

    def test_create_inspection_success(self):
        """Création inspection réussie."""
        inspection = self._create_inspection()
        created = self.repo.create(inspection)

        assert created.id is not None
        assert created.date_inspection == date(2024, 1, 15)
        assert created.heure_inspection == time(10, 30)
        assert created.branche_id == self.branche.id
        assert created.machine_id == self.machine.id

    def test_create_with_anomalies_success(self):
        """Création inspection avec anomalies."""
        inspection = self._create_inspection()
        anomalies = [
            self._create_anomalie(None, description="Fuite", criticite="Majeur"),
            self._create_anomalie(None, description="Bruit", criticite="Mineur"),
        ]
        created = self.repo.create_with_anomalies(inspection, anomalies)

        assert created.id is not None
        # Vérifier que les anomalies sont persistées
        retrieved = self.repo.get_by_id_with_anomalies(created.id)
        assert retrieved is not None
        assert len(retrieved.anomalies) == 2
        assert {a.criticite for a in retrieved.anomalies} == {"Majeur", "Mineur"}

    def test_create_duplicate_machine_datetime_raises(self):
        """Doublon machine + date/heure lève une erreur."""
        inspection1 = self._create_inspection()
        self.repo.create(inspection1)

        inspection2 = self._create_inspection()
        with pytest.raises(InspectionAlreadyExistsError):
            self.repo.create(inspection2)

    def test_create_invalid_branche_raises(self):
        """Branche invalide lève une erreur."""
        inspection = self._create_inspection(branche_id=999)
        with pytest.raises(InvalidBrancheReferenceError):
            self.repo.create(inspection)

    def test_create_invalid_machine_raises(self):
        """Machine invalide lève une erreur."""
        inspection = self._create_inspection(machine_id=999)
        with pytest.raises(InvalidBrancheReferenceError):
            self.repo.create(inspection)

    def test_create_machine_branche_mismatch_raises(self):
        """Machine n'appartenant pas à la branche lève une erreur."""
        # Créer une autre branche
        branche_repo = BrancheRepository(self._shared_session)
        branche2 = branche_repo.create(Branche(id=None, nom="Maintenance", created_at=datetime.now()))
        machine_repo = MachineRepository(self._shared_session)
        machine2 = machine_repo.create(Machine(
            id=None, nom="Presse", branche_id=branche2.id, created_at=datetime.now()
        ))

        # Essayer de créer inspection avec machine2 mais branche1
        inspection = self._create_inspection(machine_id=machine2.id, branche_id=self.branche.id)
        with pytest.raises(MachineBrancheMismatchError):
            self.repo.create(inspection)

    def test_create_invalid_criticite_raises(self):
        """Criticité invalide lève une erreur (validée par l'entité Anomalie)."""
        # La validation de la criticité se fait au niveau de l'entité Anomalie
        # Ce test vérifie que l'erreur est bien propagée
        from app.domain.exceptions.inspection import InvalidCriticiteError
        with pytest.raises(InvalidCriticiteError):
            self._create_anomalie(None, criticite="Invalide")

    # --- Tests de consultation ---

    def test_get_by_id(self):
        """Récupération par ID."""
        inspection = self.repo.create(self._create_inspection())
        found = self.repo.get_by_id(inspection.id)

        assert found is not None
        assert found.id == inspection.id

    def test_get_by_id_not_found(self):
        """ID inexistant retourne None."""
        found = self.repo.get_by_id(999)
        assert found is None

    def test_get_by_id_with_anomalies(self):
        """Récupération avec anomalies chargées."""
        inspection = self._create_inspection()
        anomalies = [self._create_anomalie(None, description="Test", criticite="Critique")]
        created = self.repo.create_with_anomalies(inspection, anomalies)

        found = self.repo.get_by_id_with_anomalies(created.id)
        assert found is not None
        assert len(found.anomalies) == 1
        assert found.anomalies[0].criticite == "Critique"

    def test_get_all(self):
        """Récupération de toutes les inspections."""
        assert self.repo.get_all() == []

        for i in range(3):
            inspection = self._create_inspection(date_inspection=date(2024, 1, i+1))
            self.repo.create(inspection)

        all_inspections = self.repo.get_all()
        assert len(all_inspections) == 3
        # Ordre décroissant par date
        assert [i.date_inspection for i in all_inspections] == [
            date(2024, 1, 3), date(2024, 1, 2), date(2024, 1, 1)
        ]

    def test_get_by_machine(self):
        """Récupération par machine."""
        # Créer une deuxième machine
        machine_repo = MachineRepository(self._shared_session)
        machine2 = machine_repo.create(Machine(
            id=None, nom="Presse", branche_id=self.branche.id, created_at=datetime.now()
        ))

        self.repo.create(self._create_inspection(machine_id=self.machine.id, date_inspection=date(2024, 1, 1)))
        self.repo.create(self._create_inspection(machine_id=self.machine.id, date_inspection=date(2024, 1, 2)))
        self.repo.create(self._create_inspection(machine_id=machine2.id, date_inspection=date(2024, 1, 3)))

        machines_m1 = self.repo.get_by_machine(self.machine.id)
        machines_m2 = self.repo.get_by_machine(machine2.id)

        assert len(machines_m1) == 2
        assert len(machines_m2) == 1

    def test_get_by_branche(self):
        """Récupération par branche."""
        branche_repo = BrancheRepository(self._shared_session)
        branche2 = branche_repo.create(Branche(id=None, nom="Maintenance", created_at=datetime.now()))
        machine_repo = MachineRepository(self._shared_session)
        machine2 = machine_repo.create(Machine(
            id=None, nom="Presse", branche_id=branche2.id, created_at=datetime.now()
        ))

        self.repo.create(self._create_inspection(machine_id=self.machine.id, branche_id=self.branche.id))
        self.repo.create(self._create_inspection(machine_id=machine2.id, branche_id=branche2.id))

        inspections_b1 = self.repo.get_by_branche(self.branche.id)
        inspections_b2 = self.repo.get_by_branche(branche2.id)

        assert len(inspections_b1) == 1
        assert len(inspections_b2) == 1

    # --- Tests de recherche avec filtres ---

    def test_search_by_machine(self):
        """Recherche par machine."""
        machine_repo = MachineRepository(self._shared_session)
        machine2 = machine_repo.create(Machine(
            id=None, nom="Presse", branche_id=self.branche.id, created_at=datetime.now()
        ))

        self.repo.create(self._create_inspection(machine_id=self.machine.id, date_inspection=date(2024, 1, 1)))
        self.repo.create(self._create_inspection(machine_id=machine2.id, date_inspection=date(2024, 1, 2)))

        results, total = self.repo.search(machine_id=self.machine.id)
        assert total == 1
        assert len(results) == 1
        assert results[0].machine_id == self.machine.id

    def test_search_by_branche(self):
        """Recherche par branche."""
        branche_repo = BrancheRepository(self._shared_session)
        branche2 = branche_repo.create(Branche(id=None, nom="Maintenance", created_at=datetime.now()))
        machine_repo = MachineRepository(self._shared_session)
        machine2 = machine_repo.create(Machine(
            id=None, nom="Presse", branche_id=branche2.id, created_at=datetime.now()
        ))

        self.repo.create(self._create_inspection(machine_id=self.machine.id, branche_id=self.branche.id))
        self.repo.create(self._create_inspection(machine_id=machine2.id, branche_id=branche2.id))

        results, total = self.repo.search(branche_id=self.branche.id)
        assert total == 1
        assert len(results) == 1

    def test_search_by_date_range(self):
        """Recherche par période."""
        self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 1)))
        self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 15)))
        self.repo.create(self._create_inspection(date_inspection=date(2024, 2, 1)))

        # Période janvier
        results, total = self.repo.search(date_debut=date(2024, 1, 1), date_fin=date(2024, 1, 31))
        assert total == 2

    def test_search_by_criticite(self):
        """Recherche par criticité d'anomalie."""
        # Inspection 1 avec anomalie Critique
        i1 = self.repo.create_with_anomalies(
            self._create_inspection(date_inspection=date(2024, 1, 1)),
            [self._create_anomalie(None, criticite="Critique")]
        )

        # Inspection 2 avec anomalie Mineur
        i2 = self.repo.create_with_anomalies(
            self._create_inspection(date_inspection=date(2024, 1, 2)),
            [self._create_anomalie(None, criticite="Mineur")]
        )

        # Inspection 3 sans anomalie
        i3 = self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 3)))

        results, total = self.repo.search(criticite="Critique")
        assert total == 1
        assert results[0].id == i1.id

        results, total = self.repo.search(criticite="Mineur")
        assert total == 1
        assert results[0].id == i2.id

    def test_search_pagination(self):
        """Pagination des résultats."""
        for i in range(10):
            self.repo.create(self._create_inspection(date_inspection=date(2024, 1, i+1)))

        results, total = self.repo.search(page=1, page_size=3)
        assert total == 10
        assert len(results) == 3

        results, total = self.repo.search(page=2, page_size=3)
        assert len(results) == 3

    def test_search_combined_filters(self):
        """Filtres combinés."""
        branche_repo = BrancheRepository(self._shared_session)
        branche2 = branche_repo.create(Branche(id=None, nom="Maintenance", created_at=datetime.now()))
        machine_repo = MachineRepository(self._shared_session)
        machine2 = machine_repo.create(Machine(
            id=None, nom="Presse", branche_id=branche2.id, created_at=datetime.now()
        ))

        self.repo.create(self._create_inspection(machine_id=self.machine.id, date_inspection=date(2024, 1, 1), branche_id=self.branche.id))
        self.repo.create(self._create_inspection(machine_id=machine2.id, date_inspection=date(2024, 1, 1), branche_id=branche2.id))

        # Filtre branche + date
        results, total = self.repo.search(branche_id=self.branche.id, date_debut=date(2024, 1, 1))
        assert total == 1
        assert results[0].branche_id == self.branche.id

    def test_search_criticite_no_duplicates(self):
        """Recherche par criticité ne duplique pas les inspections multi-anomalies."""
        inspection = self._create_inspection()
        anomalies = [
            self._create_anomalie(None, criticite="Critique"),
            self._create_anomalie(None, criticite="Majeur"),
            self._create_anomalie(None, criticite="Mineur"),
        ]
        self.repo.create_with_anomalies(inspection, anomalies)

        results, total = self.repo.search(criticite="Critique")
        assert total == 1  # Une seule inspection même avec plusieurs anomalies

    # --- Tests de modification ---

    def test_update_inspection(self):
        """Mise à jour d'une inspection."""
        created = self.repo.create(self._create_inspection())

        updated_inspection = Inspection(
            id=created.id,
            date_inspection=date(2024, 1, 20),
            heure_inspection=time(14, 0),
            branche_id=self.branche.id,
            machine_id=self.machine.id,
            temps_estime_minutes=120,
            commentaire="Modifié",
            created_at=created.created_at,
        )
        updated = self.repo.update(updated_inspection)

        assert updated.date_inspection == date(2024, 1, 20)
        assert updated.heure_inspection == time(14, 0)
        assert updated.temps_estime_minutes == 120
        assert updated.commentaire == "Modifié"

    def test_update_with_anomalies(self):
        """Mise à jour inspection avec remplacement anomalies."""
        created = self.repo.create_with_anomalies(
            self._create_inspection(),
            [self._create_anomalie(None, criticite="Mineur")]
        )

        updated = self.repo.update_with_anomalies(
            Inspection(
                id=created.id,
                date_inspection=created.date_inspection,
                heure_inspection=created.heure_inspection,
                branche_id=created.branche_id,
                machine_id=created.machine_id,
                created_at=created.created_at,
            ),
            [
                self._create_anomalie(created.id, criticite="Critique"),
                self._create_anomalie(created.id, criticite="Majeur"),
            ]
        )

        assert updated.id == created.id
        retrieved = self.repo.get_by_id_with_anomalies(updated.id)
        assert len(retrieved.anomalies) == 2
        assert {a.criticite for a in retrieved.anomalies} == {"Critique", "Majeur"}

    def test_update_nonexistent_raises(self):
        """Mise à jour inexistante lève une erreur."""
        inspection = Inspection(
            id=999, date_inspection=date(2024, 1, 1), heure_inspection=time(10, 0),
            branche_id=self.branche.id, machine_id=self.machine.id, created_at=datetime.now(),
        )
        with pytest.raises(InspectionNotFoundError):
            self.repo.update(inspection)

    def test_update_duplicate_datetime_raises(self):
        """Mise à jour créant un doublon lève une erreur."""
        i1 = self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 1)))
        i2 = self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 2)))

        # Essayer de modifier i2 pour avoir la même date/heure/machine que i1
        updated = Inspection(
            id=i2.id,
            date_inspection=date(2024, 1, 1),
            heure_inspection=time(10, 30),
            branche_id=self.branche.id,
            machine_id=self.machine.id,
            created_at=i2.created_at,
        )
        with pytest.raises(InspectionAlreadyExistsError):
            self.repo.update(updated)

    # --- Tests de suppression ---

    def test_delete_inspection(self):
        """Suppression inspection cascade anomalies."""
        created = self.repo.create_with_anomalies(
            self._create_inspection(),
            [self._create_anomalie(None, criticite="Critique")]
        )

        result = self.repo.delete(created.id)
        assert result is True

        # Vérifier que l'inspection est supprimée
        assert self.repo.get_by_id(created.id) is None

    def test_delete_nonexistent_returns_false(self):
        """Suppression inexistante retourne False."""
        result = self.repo.delete(999)
        assert result is False

    # --- Tests de comptage ---

    def test_count(self):
        """Comptage total."""
        assert self.repo.count() == 0
        self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 1)))
        self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 2)))
        assert self.repo.count() == 2

    def test_count_by_machine(self):
        """Comptage par machine."""
        machine_repo = MachineRepository(self._shared_session)
        machine2 = machine_repo.create(Machine(
            id=None, nom="Presse", branche_id=self.branche.id, created_at=datetime.now()
        ))

        assert self.repo.count_by_machine(self.machine.id) == 0
        self.repo.create(self._create_inspection(machine_id=self.machine.id, date_inspection=date(2024, 1, 1)))
        self.repo.create(self._create_inspection(machine_id=self.machine.id, date_inspection=date(2024, 1, 2)))
        self.repo.create(self._create_inspection(machine_id=machine2.id, date_inspection=date(2024, 1, 3)))

        assert self.repo.count_by_machine(self.machine.id) == 2
        assert self.repo.count_by_machine(machine2.id) == 1

    def test_count_by_branche(self):
        """Comptage par branche."""
        assert self.repo.count_by_branche(self.branche.id) == 0
        self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 1)))
        self.repo.create(self._create_inspection(date_inspection=date(2024, 1, 2)))
        assert self.repo.count_by_branche(self.branche.id) == 2

    # --- Tests anomalies individuelles ---

    def test_get_anomalies_by_inspection(self):
        """Récupération anomalies d'une inspection."""
        created = self.repo.create_with_anomalies(
            self._create_inspection(),
            [
                self._create_anomalie(None, description="A1", criticite="Critique"),
                self._create_anomalie(None, description="A2", criticite="Mineur"),
            ]
        )

        anomalies = self.repo.get_anomalies_by_inspection(created.id)
        assert len(anomalies) == 2
        assert anomalies[0].criticite == "Critique"  # Ordre par ID

    def test_create_anomalie(self):
        """Création anomalie individuelle."""
        created = self.repo.create(self._create_inspection())
        anomalie = self._create_anomalie(created.id, description="Nouvelle", criticite="Majeur")
        created_anomalie = self.repo.create_anomalie(anomalie)

        assert created_anomalie.id is not None
        assert created_anomalie.description == "Nouvelle"

    def test_update_anomalie(self):
        """Mise à jour anomalie."""
        created = self.repo.create_with_anomalies(
            self._create_inspection(),
            [self._create_anomalie(None, description="Original", criticite="Mineur")]
        )
        anomalie = created.anomalies[0]

        updated = self.repo.update_anomalie(Anomalie(
            id=anomalie.id,
            inspection_id=created.id,
            description="Modifié",
            criticite="Critique",
            created_at=anomalie.created_at,
        ))

        assert updated.description == "Modifié"
        assert updated.criticite == "Critique"

    def test_delete_anomalie(self):
        """Suppression anomalie."""
        created = self.repo.create_with_anomalies(
            self._create_inspection(),
            [self._create_anomalie(None, criticite="Mineur")]
        )
        anomalie_id = created.anomalies[0].id

        result = self.repo.delete_anomalie(anomalie_id)
        assert result is True

        anomalies = self.repo.get_anomalies_by_inspection(created.id)
        assert len(anomalies) == 0