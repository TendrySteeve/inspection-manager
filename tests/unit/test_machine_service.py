"""Tests unitaires du service de gestion des machines."""

import pytest
from contextlib import contextmanager
from sqlalchemy.orm import Session

from app.application.services.machine_service import MachineService, validate_machine_nom
from app.application.services.branche_service import BrancheService
from app.application.dto.machine_dto import MachineCreateRequest, MachineUpdateRequest
from app.application.dto.branche_dto import BrancheCreateRequest
from app.domain.exceptions.machine import (
    MachineNotFoundError,
    MachineAlreadyExistsError,
    InvalidMachineNameError,
    InvalidBrancheReferenceError,
)
from app.domain.exceptions.branche import BrancheNotFoundError
from app.infrastructure.database.session import get_test_session_factory, reset_test_database


@contextmanager
def shared_session_context(session: Session):
    """Context manager qui rend la session sans commit/rollback à la sortie."""
    try:
        yield session
    except Exception:
        session.rollback()
        raise


class TestMachineService:
    """Tests du MachineService."""

    def setup_method(self):
        """Réinitialise la base et crée une session partagée pour le test."""
        reset_test_database()
        self._shared_session = get_test_session_factory()()
        self._session_factory = lambda: shared_session_context(self._shared_session)
        self.machine_service = MachineService(session_factory=self._session_factory)
        self.branche_service = BrancheService(session_factory=self._session_factory)

        # Créer une branche par défaut pour les tests
        self.default_branche = self.branche_service.create_branche(
            BrancheCreateRequest(nom="Production")
        )

    def teardown_method(self):
        """Ferme la session partagée."""
        self._shared_session.close()

    # --- Tests de validation ---

    def test_validate_valid_names(self):
        """Noms valides passent la validation."""
        validate_machine_nom("Tour CNC")
        validate_machine_nom("Presse")
        validate_machine_nom("AB")
        validate_machine_nom("A" * 100)

    def test_validate_empty_name_raises(self):
        """Nom vide lève une erreur."""
        with pytest.raises(InvalidMachineNameError, match="vide"):
            validate_machine_nom("")

    def test_validate_whitespace_name_raises(self):
        """Nom avec espaces lève une erreur."""
        with pytest.raises(InvalidMachineNameError, match="vide"):
            validate_machine_nom("   ")

    def test_validate_too_short_raises(self):
        """Nom trop court lève une erreur."""
        with pytest.raises(InvalidMachineNameError, match="2 caractères"):
            validate_machine_nom("a")

    def test_validate_too_long_raises(self):
        """Nom trop long lève une erreur."""
        with pytest.raises(InvalidMachineNameError, match="100 caractères"):
            validate_machine_nom("a" * 101)

    # --- Tests de création ---

    def test_create_machine_success(self):
        """Création machine réussie."""
        request = MachineCreateRequest(
            nom="Tour CNC",
            branche_id=self.default_branche.id,
            numero_serie="SN12345",
            modele="DMG Mori"
        )
        response = self.machine_service.create_machine(request)

        assert response.id is not None
        assert response.nom == "Tour CNC"
        assert response.branche_id == self.default_branche.id
        assert response.branche_nom == "Production"
        assert response.numero_serie == "SN12345"
        assert response.modele == "DMG Mori"
        assert response.created_at is not None

    def test_create_machine_strips_whitespace(self):
        """Les espaces sont supprimés du nom et champs optionnels."""
        request = MachineCreateRequest(
            nom="  Tour CNC  ",
            branche_id=self.default_branche.id,
            numero_serie="  SN123  ",
            modele="  DMG  "
        )
        response = self.machine_service.create_machine(request)
        assert response.nom == "Tour CNC"
        assert response.numero_serie == "SN123"
        assert response.modele == "DMG"

    def test_create_machine_without_optional_fields(self):
        """Création sans champs optionnels."""
        request = MachineCreateRequest(
            nom="Presse",
            branche_id=self.default_branche.id
        )
        response = self.machine_service.create_machine(request)
        assert response.nom == "Presse"
        assert response.numero_serie is None
        assert response.modele is None

    def test_create_duplicate_nom_in_same_branche_raises(self):
        """Création avec nom dupliqué dans la même branche lève une erreur."""
        request = MachineCreateRequest(nom="Tour", branche_id=self.default_branche.id)
        self.machine_service.create_machine(request)

        with pytest.raises(MachineAlreadyExistsError):
            self.machine_service.create_machine(request)

    def test_create_same_nom_in_different_branche_ok(self):
        """Même nom dans des branches différentes est autorisé."""
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Maintenance"))

        request1 = MachineCreateRequest(nom="Tour", branche_id=self.default_branche.id)
        request2 = MachineCreateRequest(nom="Tour", branche_id=branche2.id)

        response1 = self.machine_service.create_machine(request1)
        response2 = self.machine_service.create_machine(request2)

        assert response1.nom == "Tour"
        assert response2.nom == "Tour"
        assert response1.branche_id != response2.branche_id

    def test_create_invalid_branche_raises(self):
        """Création avec branche inexistante lève une erreur."""
        request = MachineCreateRequest(nom="Tour", branche_id=999)
        with pytest.raises(InvalidBrancheReferenceError):
            self.machine_service.create_machine(request)

    def test_create_invalid_nom_raises(self):
        """Création avec nom invalide lève une erreur."""
        request = MachineCreateRequest(nom="A", branche_id=self.default_branche.id)  # trop court
        with pytest.raises(InvalidMachineNameError):
            self.machine_service.create_machine(request)

    def test_create_numero_serie_too_long_raises(self):
        """Création avec numéro de série trop long lève une erreur."""
        request = MachineCreateRequest(
            nom="Tour",
            branche_id=self.default_branche.id,
            numero_serie="A" * 51
        )
        with pytest.raises(InvalidMachineNameError, match="numéro de série"):
            self.machine_service.create_machine(request)

    def test_create_modele_too_long_raises(self):
        """Création avec modèle trop long lève une erreur."""
        request = MachineCreateRequest(
            nom="Tour",
            branche_id=self.default_branche.id,
            modele="A" * 101
        )
        with pytest.raises(InvalidMachineNameError, match="modèle"):
            self.machine_service.create_machine(request)

    # --- Tests de consultation ---

    def test_get_machine_by_id(self):
        """Récupération par ID."""
        request = MachineCreateRequest(nom="Presse", branche_id=self.default_branche.id)
        created = self.machine_service.create_machine(request)

        response = self.machine_service.get_machine(created.id)
        assert response is not None
        assert response.id == created.id
        assert response.nom == "Presse"
        assert response.branche_nom == "Production"

    def test_get_machine_not_found(self):
        """Récupération ID inexistant retourne None."""
        response = self.machine_service.get_machine(999)
        assert response is None

    def test_list_machines(self):
        """Liste de toutes les machines."""
        # Au début, liste vide
        response = self.machine_service.list_machines()
        assert response.total == 0
        assert response.machines == []

        # Ajouter des machines
        for nom in ["Alpha", "Beta", "Gamma"]:
            self.machine_service.create_machine(
                MachineCreateRequest(nom=nom, branche_id=self.default_branche.id)
            )

        response = self.machine_service.list_machines()
        assert response.total == 3
        assert len(response.machines) == 3
        # Vérifier l'ordre alphabétique
        assert [m.nom for m in response.machines] == ["Alpha", "Beta", "Gamma"]
        # Vérifier que branche_nom est présent
        assert all(m.branche_nom == "Production" for m in response.machines)

    def test_list_machines_by_branche(self):
        """Liste des machines d'une branche."""
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Maintenance"))

        self.machine_service.create_machine(
            MachineCreateRequest(nom="M1", branche_id=self.default_branche.id)
        )
        self.machine_service.create_machine(
            MachineCreateRequest(nom="M2", branche_id=self.default_branche.id)
        )
        self.machine_service.create_machine(
            MachineCreateRequest(nom="M3", branche_id=branche2.id)
        )

        response1 = self.machine_service.list_machines_by_branche(self.default_branche.id)
        response2 = self.machine_service.list_machines_by_branche(branche2.id)

        assert response1.total == 2
        assert response2.total == 1
        assert [m.nom for m in response1.machines] == ["M1", "M2"]
        assert [m.nom for m in response2.machines] == ["M3"]

    def test_list_machines_by_invalid_branche_raises(self):
        """Liste avec branche invalide lève une erreur."""
        with pytest.raises(BrancheNotFoundError):
            self.machine_service.list_machines_by_branche(999)

    # --- Tests de modification ---

    def test_update_machine_success(self):
        """Modification machine réussie."""
        request = MachineCreateRequest(nom="Original", branche_id=self.default_branche.id)
        created = self.machine_service.create_machine(request)

        update_request = MachineUpdateRequest(
            id=created.id,
            nom="Modifiee",
            branche_id=self.default_branche.id,
            numero_serie="NEW123",
            modele="NewModel"
        )
        response = self.machine_service.update_machine(update_request)

        assert response.id == created.id
        assert response.nom == "Modifiee"
        assert response.numero_serie == "NEW123"
        assert response.modele == "NewModel"

    def test_update_machine_move_branche(self):
        """Déplacement d'une machine vers une autre branche."""
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Maintenance"))

        request = MachineCreateRequest(nom="Tour", branche_id=self.default_branche.id)
        created = self.machine_service.create_machine(request)

        update_request = MachineUpdateRequest(
            id=created.id,
            nom="Tour",
            branche_id=branche2.id
        )
        response = self.machine_service.update_machine(update_request)

        assert response.branche_id == branche2.id
        assert response.branche_nom == "Maintenance"

        # Vérifier qu'elle n'est plus dans l'ancienne branche
        list1 = self.machine_service.list_machines_by_branche(self.default_branche.id)
        list2 = self.machine_service.list_machines_by_branche(branche2.id)
        assert list1.total == 0
        assert list2.total == 1

    def test_update_nonexistent_raises(self):
        """Modification ID inexistant lève une erreur."""
        update_request = MachineUpdateRequest(id=999, nom="Nouveau", branche_id=self.default_branche.id)
        with pytest.raises(MachineNotFoundError):
            self.machine_service.update_machine(update_request)

    def test_update_duplicate_nom_in_same_branche_raises(self):
        """Modification avec nom dupliqué dans la même branche lève une erreur."""
        self.machine_service.create_machine(MachineCreateRequest(nom="Machine1", branche_id=self.default_branche.id))
        created2 = self.machine_service.create_machine(MachineCreateRequest(nom="Machine2", branche_id=self.default_branche.id))

        update_request = MachineUpdateRequest(id=created2.id, nom="Machine1", branche_id=self.default_branche.id)
        with pytest.raises(MachineAlreadyExistsError):
            self.machine_service.update_machine(update_request)

    def test_update_invalid_branche_raises(self):
        """Modification avec branche invalide lève une erreur."""
        created = self.machine_service.create_machine(MachineCreateRequest(nom="Tour", branche_id=self.default_branche.id))

        update_request = MachineUpdateRequest(id=created.id, nom="Tour", branche_id=999)
        with pytest.raises(InvalidBrancheReferenceError):
            self.machine_service.update_machine(update_request)

    def test_update_invalid_nom_raises(self):
        """Modification avec nom invalide lève une erreur."""
        created = self.machine_service.create_machine(MachineCreateRequest(nom="Original", branche_id=self.default_branche.id))

        update_request = MachineUpdateRequest(id=created.id, nom="A", branche_id=self.default_branche.id)  # trop court
        with pytest.raises(InvalidMachineNameError):
            self.machine_service.update_machine(update_request)

    # --- Tests de suppression ---

    def test_delete_machine_success(self):
        """Suppression machine réussie."""
        created = self.machine_service.create_machine(MachineCreateRequest(nom="ASupprimer", branche_id=self.default_branche.id))
        result = self.machine_service.delete_machine(created.id)
        assert result is True

        # Vérifier que supprimée
        assert self.machine_service.get_machine(created.id) is None

    def test_delete_nonexistent_returns_false(self):
        """Suppression inexistant retourne False."""
        result = self.machine_service.delete_machine(999)
        assert result is False