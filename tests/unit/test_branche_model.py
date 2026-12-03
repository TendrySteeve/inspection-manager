"""Tests unitaires du modèle branche et validations."""

import pytest
from datetime import datetime

from app.domain.entities.branche import Branche
from app.domain.exceptions.branche import InvalidBrancheNameError


class TestBrancheEntity:
    """Tests de l'entité Branche."""

    def test_valid_branche_creation(self):
        """Création d'une branche valide."""
        branche = Branche(
            id=1,
            nom="Production",
            created_at=datetime.now(),
        )
        assert branche.id == 1
        assert branche.nom == "Production"

    def test_branche_without_id(self):
        """Branche non persistée (id=None)."""
        branche = Branche(
            id=None,
            nom="Maintenance",
            created_at=datetime.now(),
        )
        assert branche.id is None

    def test_empty_nom_raises(self):
        """Nom vide lève une erreur."""
        with pytest.raises(ValueError, match="ne peut pas être vide"):
            Branche(
                id=1,
                nom="",
                created_at=datetime.now(),
            )

    def test_whitespace_nom_raises(self):
        """Nom avec seulement des espaces lève une erreur."""
        with pytest.raises(ValueError, match="ne peut pas être vide"):
            Branche(
                id=1,
                nom="   ",
                created_at=datetime.now(),
            )

    def test_nom_too_long_raises(self):
        """Nom > 100 caractères lève une erreur."""
        with pytest.raises(ValueError, match="100 caractères"):
            Branche(
                id=1,
                nom="a" * 101,
                created_at=datetime.now(),
            )

    def test_nom_too_short_raises(self):
        """Nom < 2 caractères lève une erreur."""
        with pytest.raises(ValueError, match="2 caractères"):
            Branche(
                id=1,
                nom="a",
                created_at=datetime.now(),
            )


class TestBrancheNameValidation:
    """Tests de la validation du nom de branche."""

    def test_valid_names(self):
        """Noms valides."""
        validate_branche_nom("Production")
        validate_branche_nom("Maintenance")
        validate_branche_nom("A" * 2)
        validate_branche_nom("A" * 100)
        validate_branche_nom("Branche_1")
        validate_branche_nom("Branche-2")

    def test_empty_name_raises(self):
        """Nom vide lève une erreur."""
        with pytest.raises(InvalidBrancheNameError, match="vide"):
            validate_branche_nom("")

    def test_whitespace_name_raises(self):
        """Nom avec espaces lève une erreur."""
        with pytest.raises(InvalidBrancheNameError, match="vide"):
            validate_branche_nom("   ")

    def test_name_too_short_raises(self):
        """Nom trop court lève une erreur."""
        with pytest.raises(InvalidBrancheNameError, match="2 caractères"):
            validate_branche_nom("a")

    def test_name_too_long_raises(self):
        """Nom trop long lève une erreur."""
        with pytest.raises(InvalidBrancheNameError, match="100 caractères"):
            validate_branche_nom("a" * 101)


# Import pour les tests de validation
from app.application.services.branche_service import validate_branche_nom