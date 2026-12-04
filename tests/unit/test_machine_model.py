"""Tests unitaires du modèle machine et validations."""

import pytest
from datetime import datetime

from app.domain.entities.machine import Machine
from app.domain.exceptions.machine import InvalidMachineNameError
from app.application.services.machine_service import validate_machine_nom


class TestMachineEntity:
    """Tests de l'entité Machine."""

    def test_valid_machine_creation(self):
        """Création d'une machine valide."""
        machine = Machine(
            id=1,
            nom="Tour CNC",
            branche_id=1,
            numero_serie="SN12345",
            modele="DMG Mori",
            created_at=datetime.now(),
        )
        assert machine.id == 1
        assert machine.nom == "Tour CNC"
        assert machine.branche_id == 1
        assert machine.numero_serie == "SN12345"
        assert machine.modele == "DMG Mori"

    def test_machine_without_optional_fields(self):
        """Machine sans champs optionnels."""
        machine = Machine(
            id=None,
            nom="Presse",
            branche_id=2,
        )
        assert machine.numero_serie is None
        assert machine.modele is None
        assert machine.created_at is None

    def test_empty_nom_raises(self):
        """Nom vide lève une erreur."""
        with pytest.raises(ValueError, match="ne peut pas être vide"):
            Machine(
                id=1,
                nom="",
                branche_id=1,
                created_at=datetime.now(),
            )

    def test_whitespace_nom_raises(self):
        """Nom avec seulement des espaces lève une erreur."""
        with pytest.raises(ValueError, match="ne peut pas être vide"):
            Machine(
                id=1,
                nom="   ",
                branche_id=1,
                created_at=datetime.now(),
            )

    def test_nom_too_long_raises(self):
        """Nom > 100 caractères lève une erreur."""
        with pytest.raises(ValueError, match="100 caractères"):
            Machine(
                id=1,
                nom="a" * 101,
                branche_id=1,
                created_at=datetime.now(),
            )

    def test_nom_too_short_raises(self):
        """Nom < 2 caractères lève une erreur."""
        with pytest.raises(ValueError, match="2 caractères"):
            Machine(
                id=1,
                nom="a",
                branche_id=1,
                created_at=datetime.now(),
            )

    def test_invalid_branche_id_raises(self):
        """branche_id invalide lève une erreur."""
        with pytest.raises(ValueError, match="branche valide"):
            Machine(
                id=1,
                nom="Machine",
                branche_id=0,
                created_at=datetime.now(),
            )
        with pytest.raises(ValueError, match="branche valide"):
            Machine(
                id=1,
                nom="Machine",
                branche_id=-1,
                created_at=datetime.now(),
            )

    def test_numero_serie_too_long_raises(self):
        """Numéro de série trop long lève une erreur."""
        with pytest.raises(ValueError, match="50 caractères"):
            Machine(
                id=1,
                nom="Machine",
                branche_id=1,
                numero_serie="a" * 51,
                created_at=datetime.now(),
            )

    def test_modele_too_long_raises(self):
        """Modèle trop long lève une erreur."""
        with pytest.raises(ValueError, match="100 caractères"):
            Machine(
                id=1,
                nom="Machine",
                branche_id=1,
                modele="a" * 101,
                created_at=datetime.now(),
            )


class TestMachineNameValidation:
    """Tests de la validation du nom de machine."""

    def test_valid_names(self):
        """Noms valides."""
        validate_machine_nom("Tour CNC")
        validate_machine_nom("Presse")
        validate_machine_nom("AB")
        validate_machine_nom("A" * 100)

    def test_empty_name_raises(self):
        """Nom vide lève une erreur."""
        with pytest.raises(InvalidMachineNameError, match="vide"):
            validate_machine_nom("")

    def test_whitespace_name_raises(self):
        """Nom avec espaces lève une erreur."""
        with pytest.raises(InvalidMachineNameError, match="vide"):
            validate_machine_nom("   ")

    def test_name_too_short_raises(self):
        """Nom trop court lève une erreur."""
        with pytest.raises(InvalidMachineNameError, match="2 caractères"):
            validate_machine_nom("a")

    def test_name_too_long_raises(self):
        """Nom trop long lève une erreur."""
        with pytest.raises(InvalidMachineNameError, match="100 caractères"):
            validate_machine_nom("a" * 101)