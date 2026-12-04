"""Tests unitaires du repository machine."""

import pytest
from app.infrastructure.database.repositories import MachineRepository, BrancheRepository
from app.infrastructure.database.session import get_test_session, reset_test_database
from app.domain.entities.machine import Machine
from app.domain.entities.branche import Branche
from app.domain.exceptions.machine import (
    MachineAlreadyExistsError,
    MachineNotFoundError,
    InvalidBrancheReferenceError,
)
from datetime import datetime


class TestMachineRepository:
    """Tests du MachineRepository."""

    def setup_method(self):
        """Réinitialise la base de test avant chaque test."""
        reset_test_database()

    def _create_branche(self, session, nom="Production"):
        """Helper pour créer une branche."""
        branche_repo = BrancheRepository(session)
        branche = Branche(id=None, nom=nom, created_at=datetime.now())
        return branche_repo.create(branche)

    def test_create_machine(self):
        """Création d'une machine."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            machine = Machine(
                id=None,
                nom="Tour CNC",
                branche_id=branche.id,
                numero_serie="SN123",
                modele="DMG",
                created_at=datetime.now(),
            )
            created = repo.create(machine)

            assert created.id is not None
            assert created.nom == "Tour CNC"
            assert created.branche_id == branche.id
            assert created.numero_serie == "SN123"
            assert created.modele == "DMG"

    def test_create_duplicate_nom_in_same_branche_raises(self):
        """Création avec nom dupliqué dans la même branche lève une erreur."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            machine1 = Machine(
                id=None,
                nom="Tour",
                branche_id=branche.id,
                created_at=datetime.now(),
            )
            repo.create(machine1)

            machine2 = Machine(
                id=None,
                nom="Tour",
                branche_id=branche.id,
                created_at=datetime.now(),
            )
            with pytest.raises(MachineAlreadyExistsError):
                repo.create(machine2)

    def test_create_same_nom_in_different_branche_ok(self):
        """Même nom dans des branches différentes est autorisé."""
        with get_test_session() as session:
            branche1 = self._create_branche(session, "Production")
            branche2 = self._create_branche(session, "Maintenance")
            repo = MachineRepository(session)

            machine1 = Machine(id=None, nom="Tour", branche_id=branche1.id, created_at=datetime.now())
            machine2 = Machine(id=None, nom="Tour", branche_id=branche2.id, created_at=datetime.now())
            created1 = repo.create(machine1)
            created2 = repo.create(machine2)

            assert created1.nom == "Tour"
            assert created2.nom == "Tour"
            assert created1.branche_id != created2.branche_id

    def test_create_invalid_branche_raises(self):
        """Création avec branche inexistante lève une erreur."""
        with get_test_session() as session:
            repo = MachineRepository(session)
            machine = Machine(
                id=None,
                nom="Tour",
                branche_id=999,  # Branche inexistante
                created_at=datetime.now(),
            )
            with pytest.raises(InvalidBrancheReferenceError):
                repo.create(machine)

    def test_get_by_id(self):
        """Récupération par ID."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            machine = Machine(
                id=None,
                nom="Presse",
                branche_id=branche.id,
                created_at=datetime.now(),
            )
            created = repo.create(machine)

            found = repo.get_by_id(created.id)
            assert found is not None
            assert found.id == created.id
            assert found.nom == "Presse"

    def test_get_by_id_not_found(self):
        """Récupération par ID inexistant retourne None."""
        with get_test_session() as session:
            repo = MachineRepository(session)
            found = repo.get_by_id(999)
            assert found is None

    def test_get_all(self):
        """Récupération de toutes les machines."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            assert repo.get_all() == []

            for nom in ["Alpha", "Beta", "Gamma"]:
                machine = Machine(id=None, nom=nom, branche_id=branche.id, created_at=datetime.now())
                repo.create(machine)

            all_machines = repo.get_all()
            assert len(all_machines) == 3
            assert [m.nom for m in all_machines] == ["Alpha", "Beta", "Gamma"]

    def test_get_by_branche(self):
        """Récupération des machines par branche."""
        with get_test_session() as session:
            branche1 = self._create_branche(session, "Production")
            branche2 = self._create_branche(session, "Maintenance")
            repo = MachineRepository(session)

            for nom in ["M1", "M2"]:
                repo.create(Machine(id=None, nom=nom, branche_id=branche1.id, created_at=datetime.now()))
            repo.create(Machine(id=None, nom="M3", branche_id=branche2.id, created_at=datetime.now()))

            machines_b1 = repo.get_by_branche(branche1.id)
            machines_b2 = repo.get_by_branche(branche2.id)

            assert len(machines_b1) == 2
            assert len(machines_b2) == 1
            assert [m.nom for m in machines_b1] == ["M1", "M2"]

    def test_update_machine(self):
        """Mise à jour d'une machine."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            machine = Machine(
                id=None,
                nom="Original",
                branche_id=branche.id,
                created_at=datetime.now(),
            )
            created = repo.create(machine)

            # Modifier
            updated_machine = Machine(
                id=created.id,
                nom="Modifiee",
                branche_id=branche.id,
                numero_serie="NEW123",
                modele="NewModel",
                created_at=created.created_at,
            )
            updated = repo.update(updated_machine)

            assert updated.nom == "Modifiee"
            assert updated.numero_serie == "NEW123"
            assert updated.modele == "NewModel"
            assert updated.id == created.id

    def test_update_nonexistent_raises(self):
        """Mise à jour de machine inexistante lève une erreur."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            machine = Machine(
                id=999,
                nom="Ghost",
                branche_id=branche.id,
                created_at=datetime.now(),
            )
            with pytest.raises(MachineNotFoundError):
                repo.update(machine)

    def test_update_duplicate_nom_in_same_branche_raises(self):
        """Mise à jour avec nom dupliqué dans la même branche lève une erreur."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            m1 = repo.create(Machine(id=None, nom="Machine1", branche_id=branche.id, created_at=datetime.now()))
            m2 = repo.create(Machine(id=None, nom="Machine2", branche_id=branche.id, created_at=datetime.now()))

            # Essayer de renommer m2 en "Machine1"
            updated_machine = Machine(
                id=m2.id,
                nom="Machine1",
                branche_id=branche.id,
                created_at=m2.created_at,
            )
            with pytest.raises(MachineAlreadyExistsError):
                repo.update(updated_machine)

    def test_update_move_to_different_branche(self):
        """Déplacement d'une machine vers une autre branche."""
        with get_test_session() as session:
            branche1 = self._create_branche(session, "Production")
            branche2 = self._create_branche(session, "Maintenance")
            repo = MachineRepository(session)

            machine = repo.create(Machine(id=None, nom="Tour", branche_id=branche1.id, created_at=datetime.now()))

            # Déplacer vers branche2
            updated_machine = Machine(
                id=machine.id,
                nom="Tour",
                branche_id=branche2.id,
                created_at=machine.created_at,
            )
            updated = repo.update(updated_machine)

            assert updated.branche_id == branche2.id
            # Vérifier qu'elle n'est plus dans branche1
            assert len(repo.get_by_branche(branche1.id)) == 0
            assert len(repo.get_by_branche(branche2.id)) == 1

    def test_update_invalid_branche_raises(self):
        """Mise à jour avec branche invalide lève une erreur."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            machine = repo.create(Machine(id=None, nom="Tour", branche_id=branche.id, created_at=datetime.now()))

            updated_machine = Machine(
                id=machine.id,
                nom="Tour",
                branche_id=999,  # Branche inexistante
                created_at=machine.created_at,
            )
            with pytest.raises(InvalidBrancheReferenceError):
                repo.update(updated_machine)

    def test_delete_machine(self):
        """Suppression d'une machine."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            machine = repo.create(Machine(id=None, nom="ASupprimer", branche_id=branche.id, created_at=datetime.now()))

            result = repo.delete(machine.id)
            assert result is True

            # Vérifier que supprimée
            assert repo.get_by_id(machine.id) is None

    def test_delete_nonexistent_returns_false(self):
        """Suppression d'inexistant retourne False."""
        with get_test_session() as session:
            repo = MachineRepository(session)
            result = repo.delete(999)
            assert result is False

    def test_count_machines(self):
        """Comptage des machines."""
        with get_test_session() as session:
            branche = self._create_branche(session)
            repo = MachineRepository(session)
            assert repo.count() == 0

            for i in range(3):
                repo.create(Machine(id=None, nom=f"M{i}", branche_id=branche.id, created_at=datetime.now()))

            assert repo.count() == 3

    def test_count_by_branche(self):
        """Comptage par branche."""
        with get_test_session() as session:
            branche1 = self._create_branche(session, "Production")
            branche2 = self._create_branche(session, "Maintenance")
            repo = MachineRepository(session)

            assert repo.count_by_branche(branche1.id) == 0
            assert repo.count_by_branche(branche2.id) == 0

            repo.create(Machine(id=None, nom="M1", branche_id=branche1.id, created_at=datetime.now()))
            repo.create(Machine(id=None, nom="M2", branche_id=branche1.id, created_at=datetime.now()))
            repo.create(Machine(id=None, nom="M3", branche_id=branche2.id, created_at=datetime.now()))

            assert repo.count_by_branche(branche1.id) == 2
            assert repo.count_by_branche(branche2.id) == 1