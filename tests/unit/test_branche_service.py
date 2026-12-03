"""Tests unitaires du service de gestion des branches."""

import pytest
from contextlib import contextmanager
from sqlalchemy.orm import Session

from app.application.services.branche_service import BrancheService, validate_branche_nom
from app.application.dto.branche_dto import BrancheCreateRequest, BrancheUpdateRequest
from app.domain.exceptions.branche import (
    BrancheNotFoundError,
    BrancheAlreadyExistsError,
    InvalidBrancheNameError,
)
from app.infrastructure.database.session import get_test_session_factory, reset_test_database


@contextmanager
def shared_session_context(session: Session):
    """Context manager qui rend la session sans commit/rollback à la sortie."""
    try:
        yield session
    except Exception:
        session.rollback()
        raise


class TestBrancheService:
    """Tests du BrancheService."""

    def setup_method(self):
        """Réinitialise la base et crée une session partagée pour le test."""
        reset_test_database()
        self._shared_session = get_test_session_factory()()
        self._session_factory = lambda: shared_session_context(self._shared_session)
        self.service = BrancheService(session_factory=self._session_factory)

    def teardown_method(self):
        """Ferme la session partagée."""
        self._shared_session.close()

    # --- Tests de validation ---

    def test_validate_valid_names(self):
        """Noms valides passent la validation."""
        validate_branche_nom("Production")
        validate_branche_nom("Maintenance")
        validate_branche_nom("AB")
        validate_branche_nom("A" * 100)

    def test_validate_empty_name_raises(self):
        """Nom vide lève une erreur."""
        with pytest.raises(InvalidBrancheNameError, match="vide"):
            validate_branche_nom("")

    def test_validate_whitespace_name_raises(self):
        """Nom avec espaces lève une erreur."""
        with pytest.raises(InvalidBrancheNameError, match="vide"):
            validate_branche_nom("   ")

    def test_validate_too_short_raises(self):
        """Nom trop court lève une erreur."""
        with pytest.raises(InvalidBrancheNameError, match="2 caractères"):
            validate_branche_nom("a")

    def test_validate_too_long_raises(self):
        """Nom trop long lève une erreur."""
        with pytest.raises(InvalidBrancheNameError, match="100 caractères"):
            validate_branche_nom("a" * 101)

    # --- Tests de création ---

    def test_create_branche_success(self):
        """Création branche réussie."""
        request = BrancheCreateRequest(nom="Production")
        response = self.service.create_branche(request)

        assert response.id is not None
        assert response.nom == "Production"
        assert response.created_at is not None

    def test_create_branche_strips_whitespace(self):
        """Les espaces sont supprimés du nom."""
        request = BrancheCreateRequest(nom="  Production  ")
        response = self.service.create_branche(request)
        assert response.nom == "Production"

    def test_create_duplicate_nom_raises(self):
        """Création avec nom dupliqué lève une erreur."""
        request = BrancheCreateRequest(nom="Production")
        self.service.create_branche(request)

        with pytest.raises(BrancheAlreadyExistsError):
            self.service.create_branche(request)

    def test_create_invalid_nom_raises(self):
        """Création avec nom invalide lève une erreur."""
        request = BrancheCreateRequest(nom="A")  # trop court
        with pytest.raises(InvalidBrancheNameError):
            self.service.create_branche(request)

    # --- Tests de consultation ---

    def test_get_branche_by_id(self):
        """Récupération par ID."""
        request = BrancheCreateRequest(nom="Production")
        created = self.service.create_branche(request)

        response = self.service.get_branche(created.id)
        assert response is not None
        assert response.id == created.id
        assert response.nom == "Production"

    def test_get_branche_not_found(self):
        """Récupération ID inexistant retourne None."""
        response = self.service.get_branche(999)
        assert response is None

    def test_get_branche_by_nom(self):
        """Récupération par nom."""
        request = BrancheCreateRequest(nom="Maintenance")
        self.service.create_branche(request)

        response = self.service.get_branche_by_nom("Maintenance")
        assert response is not None
        assert response.nom == "Maintenance"

    def test_get_branche_by_nom_not_found(self):
        """Récupération nom inexistant retourne None."""
        response = self.service.get_branche_by_nom("Inexistant")
        assert response is None

    def test_list_branches(self):
        """Liste de toutes les branches."""
        # Au début, liste vide
        response = self.service.list_branches()
        assert response.total == 0
        assert response.branches == []

        # Ajouter des branches
        for nom in ["Alpha", "Beta", "Gamma"]:
            self.service.create_branche(BrancheCreateRequest(nom=nom))

        response = self.service.list_branches()
        assert response.total == 3
        assert len(response.branches) == 3
        # Vérifier l'ordre alphabétique
        assert [b.nom for b in response.branches] == ["Alpha", "Beta", "Gamma"]

    # --- Tests de modification ---

    def test_update_branche_success(self):
        """Modification branche réussie."""
        request = BrancheCreateRequest(nom="Original")
        created = self.service.create_branche(request)

        update_request = BrancheUpdateRequest(id=created.id, nom="Modifiee")
        response = self.service.update_branche(update_request)

        assert response.id == created.id
        assert response.nom == "Modifiee"

    def test_update_nonexistent_raises(self):
        """Modification ID inexistant lève une erreur."""
        update_request = BrancheUpdateRequest(id=999, nom="Nouveau")
        with pytest.raises(BrancheNotFoundError):
            self.service.update_branche(update_request)

    def test_update_duplicate_nom_raises(self):
        """Modification avec nom dupliqué lève une erreur."""
        self.service.create_branche(BrancheCreateRequest(nom="Branche1"))
        created2 = self.service.create_branche(BrancheCreateRequest(nom="Branche2"))

        update_request = BrancheUpdateRequest(id=created2.id, nom="Branche1")
        with pytest.raises(BrancheAlreadyExistsError):
            self.service.update_branche(update_request)

    def test_update_invalid_nom_raises(self):
        """Modification avec nom invalide lève une erreur."""
        created = self.service.create_branche(BrancheCreateRequest(nom="Original"))
        update_request = BrancheUpdateRequest(id=created.id, nom="A")  # trop court
        with pytest.raises(InvalidBrancheNameError):
            self.service.update_branche(update_request)

    # --- Tests de suppression ---

    def test_delete_branche_success(self):
        """Suppression branche réussie."""
        created = self.service.create_branche(BrancheCreateRequest(nom="ASupprimer"))
        result = self.service.delete_branche(created.id)
        assert result is True

        # Vérifier que supprimée
        assert self.service.get_branche(created.id) is None

    def test_delete_nonexistent_returns_false(self):
        """Suppression inexistant retourne False."""
        result = self.service.delete_branche(999)
        assert result is False