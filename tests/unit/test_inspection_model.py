"""Tests unitaires des modèles inspection et anomalie."""

import pytest
from datetime import date, time, datetime

from app.domain.entities.inspection import Inspection, CriticiteLevel
from app.domain.entities.anomalie import Anomalie
from app.domain.exceptions.inspection import (
    InvalidInspectionDataError,
    InvalidCriticiteError,
    InvalidAnomalieDataError,
)


class TestCriticiteLevel:
    """Tests de l'enum CriticiteLevel."""

    def test_values(self):
        """Valeurs disponibles."""
        assert CriticiteLevel.CRITIQUE.value == "Critique"
        assert CriticiteLevel.MAJEUR.value == "Majeur"
        assert CriticiteLevel.MINEUR.value == "Mineur"
        assert CriticiteLevel.INFORMATION.value == "Information"

    def test_is_valid(self):
        """Validation des valeurs."""
        assert CriticiteLevel.is_valid("Critique")
        assert CriticiteLevel.is_valid("Majeur")
        assert CriticiteLevel.is_valid("Mineur")
        assert CriticiteLevel.is_valid("Information")
        assert not CriticiteLevel.is_valid("Invalide")
        assert not CriticiteLevel.is_valid("critique")  # sensible à la casse


class TestInspectionEntity:
    """Tests de l'entité Inspection."""

    def test_valid_inspection(self):
        """Création d'une inspection valide."""
        inspection = Inspection(
            id=1,
            date_inspection=date(2024, 1, 15),
            heure_inspection=time(10, 30),
            branche_id=1,
            machine_id=1,
            temps_estime_minutes=60,
            commentaire="Inspection de routine",
            created_at=datetime.now(),
        )
        assert inspection.id == 1
        assert inspection.date_inspection == date(2024, 1, 15)
        assert inspection.heure_inspection == time(10, 30)
        assert inspection.branche_id == 1
        assert inspection.machine_id == 1
        assert inspection.temps_estime_minutes == 60
        assert inspection.commentaire == "Inspection de routine"

    def test_inspection_without_optional_fields(self):
        """Inspection sans champs optionnels."""
        inspection = Inspection(
            id=None,
            date_inspection=date(2024, 1, 15),
            heure_inspection=time(10, 30),
            branche_id=1,
            machine_id=1,
        )
        assert inspection.temps_estime_minutes is None
        assert inspection.commentaire is None

    def test_missing_date_raises(self):
        """Date manquante lève une erreur."""
        with pytest.raises(ValueError, match="date d'inspection est obligatoire"):
            Inspection(
                id=1,
                date_inspection=None,  # type: ignore
                heure_inspection=time(10, 30),
                branche_id=1,
                machine_id=1,
            )

    def test_missing_heure_raises(self):
        """Heure manquante lève une erreur."""
        with pytest.raises(ValueError, match="heure d'inspection est obligatoire"):
            Inspection(
                id=1,
                date_inspection=date(2024, 1, 15),
                heure_inspection=None,  # type: ignore
                branche_id=1,
                machine_id=1,
            )

    def test_invalid_branche_id_raises(self):
        """ID branche invalide lève une erreur."""
        with pytest.raises(ValueError, match="entier positif"):
            Inspection(
                id=1,
                date_inspection=date(2024, 1, 15),
                heure_inspection=time(10, 30),
                branche_id=0,
                machine_id=1,
            )
        with pytest.raises(ValueError, match="entier positif"):
            Inspection(
                id=1,
                date_inspection=date(2024, 1, 15),
                heure_inspection=time(10, 30),
                branche_id=-1,
                machine_id=1,
            )

    def test_invalid_machine_id_raises(self):
        """ID machine invalide lève une erreur."""
        with pytest.raises(ValueError, match="entier positif"):
            Inspection(
                id=1,
                date_inspection=date(2024, 1, 15),
                heure_inspection=time(10, 30),
                branche_id=1,
                machine_id=0,
            )

    def test_temps_estime_negative_raises(self):
        """Temps estimé négatif lève une erreur."""
        with pytest.raises(ValueError, match="entier positif ou nul"):
            Inspection(
                id=1,
                date_inspection=date(2024, 1, 15),
                heure_inspection=time(10, 30),
                branche_id=1,
                machine_id=1,
                temps_estime_minutes=-1,
            )

    def test_temps_estime_too_large_raises(self):
        """Temps estimé trop grand lève une erreur."""
        with pytest.raises(ValueError, match="9999 minutes"):
            Inspection(
                id=1,
                date_inspection=date(2024, 1, 15),
                heure_inspection=time(10, 30),
                branche_id=1,
                machine_id=1,
                temps_estime_minutes=10000,
            )

    def test_commentaire_too_long_raises(self):
        """Commentaire trop long lève une erreur."""
        with pytest.raises(ValueError, match="2000 caractères"):
            Inspection(
                id=1,
                date_inspection=date(2024, 1, 15),
                heure_inspection=time(10, 30),
                branche_id=1,
                machine_id=1,
                commentaire="a" * 2001,
            )

    def test_datetime_inspection_property(self):
        """Propriété datetime_inspection combine date et heure."""
        inspection = Inspection(
            id=1,
            date_inspection=date(2024, 1, 15),
            heure_inspection=time(10, 30),
            branche_id=1,
            machine_id=1,
        )
        dt = inspection.datetime_inspection
        assert dt == datetime(2024, 1, 15, 10, 30)


class TestAnomalieEntity:
    """Tests de l'entité Anomalie."""

    def test_valid_anomalie(self):
        """Création d'une anomalie valide."""
        anomalie = Anomalie(
            id=1,
            inspection_id=1,
            description="Fuite hydraulique détectée",
            criticite="Majeur",
            created_at=datetime.now(),
        )
        assert anomalie.id == 1
        assert anomalie.inspection_id == 1
        assert anomalie.description == "Fuite hydraulique détectée"
        assert anomalie.criticite == "Majeur"

    def test_anomalie_strips_description(self):
        """La description est nettoyée des espaces."""
        anomalie = Anomalie(
            id=1,
            inspection_id=1,
            description="  Fuite  ",
            criticite="Mineur",
            created_at=datetime.now(),
        )
        assert anomalie.description_stripped == "Fuite"

    def test_invalid_inspection_id_raises(self):
        """ID inspection invalide lève une erreur."""
        with pytest.raises(ValueError, match="entier positif"):
            Anomalie(
                id=1,
                inspection_id=0,
                description="Test",
                criticite="Mineur",
                created_at=datetime.now(),
            )

    def test_empty_description_raises(self):
        """Description vide lève une erreur."""
        with pytest.raises(ValueError, match="ne peut pas être vide"):
            Anomalie(
                id=1,
                inspection_id=1,
                description="",
                criticite="Mineur",
                created_at=datetime.now(),
            )
        with pytest.raises(ValueError, match="ne peut pas être vide"):
            Anomalie(
                id=1,
                inspection_id=1,
                description="   ",
                criticite="Mineur",
                created_at=datetime.now(),
            )

    def test_description_too_long_raises(self):
        """Description trop longue lève une erreur."""
        with pytest.raises(ValueError, match="1000 caractères"):
            Anomalie(
                id=1,
                inspection_id=1,
                description="a" * 1001,
                criticite="Mineur",
                created_at=datetime.now(),
            )

    def test_invalid_criticite_raises(self):
        """Criticité invalide lève une erreur."""
        from app.domain.exceptions.inspection import InvalidCriticiteError
        with pytest.raises(InvalidCriticiteError, match="Criticité invalide"):
            Anomalie(
                id=1,
                inspection_id=1,
                description="Test",
                criticite="Invalide",
                created_at=datetime.now(),
            )


class TestAnomalieDTO:
    """Tests du DTO AnomalieDTO."""

    def test_valid_dto(self):
        """DTO valide."""
        from app.application.dto.inspection_dto import AnomalieDTO
        dto = AnomalieDTO(description="Fuite", criticite="Majeur")
        assert dto.description == "Fuite"
        assert dto.criticite == "Majeur"

    def test_empty_description_raises(self):
        """Description vide lève une erreur."""
        from app.application.dto.inspection_dto import AnomalieDTO
        from app.domain.exceptions.inspection import InvalidAnomalieDataError
        with pytest.raises(InvalidAnomalieDataError, match="ne peut pas être vide"):
            AnomalieDTO(description="", criticite="Mineur")

    def test_invalid_criticite_raises(self):
        """Criticité invalide lève une erreur."""
        from app.application.dto.inspection_dto import AnomalieDTO
        from app.domain.exceptions.inspection import InvalidCriticiteError
        with pytest.raises(InvalidCriticiteError, match="Criticité invalide"):
            AnomalieDTO(description="Test", criticite="Invalide")

    def test_description_too_long_raises(self):
        """Description trop longue lève une erreur."""
        from app.application.dto.inspection_dto import AnomalieDTO
        from app.domain.exceptions.inspection import InvalidAnomalieDataError
        with pytest.raises(InvalidAnomalieDataError, match="1000 caractères"):
            AnomalieDTO(description="a" * 1001, criticite="Mineur")