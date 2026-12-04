"""Tests d'intégration pour les parcours utilisateur principaux."""

import pytest
from datetime import date, time
from contextlib import contextmanager

from app.application.services import (
    AuthService,
    BrancheService,
    MachineService,
    InspectionService,
    ExportService,
)
from app.application.dto.auth_dto import InitAdminRequest, LoginRequest
from app.application.dto.branche_dto import BrancheCreateRequest
from app.application.dto.machine_dto import MachineCreateRequest
from app.application.dto.inspection_dto import InspectionCreateRequest, InspectionUpdateRequest, AnomalieDTO
from app.domain.exceptions.auth import InvalidCredentialsError, AdminAlreadyInitializedError
from app.domain.exceptions.branche import BrancheAlreadyExistsError
from app.domain.exceptions.machine import MachineAlreadyExistsError
from app.domain.exceptions.machine import MachineNotFoundError
from app.domain.exceptions.inspection import InvalidCriticiteError
from app.infrastructure.database.session import get_test_session_factory, reset_test_database


@contextmanager
def shared_session_context(session):
    """Context manager qui commit la session à la sortie si pas d'exception."""
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise


def make_session_factory(session):
    """Crée une factory qui retourne le même context manager de session."""
    return lambda: shared_session_context(session)


class TestUserJourney:
    """Tests des parcours utilisateur complets."""

    def setup_method(self):
        """Réinitialise la base et crée une session partagée."""
        reset_test_database()
        self._shared_session = get_test_session_factory()()
        self._session_factory = make_session_factory(self._shared_session)

        self.auth_service = AuthService(session_factory=self._session_factory)
        self.branche_service = BrancheService(session_factory=self._session_factory)
        self.machine_service = MachineService(session_factory=self._session_factory)
        self.inspection_service = InspectionService(session_factory=self._session_factory)
        self.export_service = ExportService(self.inspection_service)

    def teardown_method(self):
        """Ferme la session partagée."""
        self._shared_session.close()

    def test_journey_1_first_install_and_login(self):
        """
        Parcours 1 : Première installation et création du compte administrateur.
        """
        # Vérifier que l'initialisation est requise
        assert self.auth_service.requires_initialization() is True

        # Créer le premier administrateur
        request = InitAdminRequest(
            username="admin",
            password="AdminPass123",
            password_confirm="AdminPass123"
        )
        response = self.auth_service.initialize_admin(request)

        assert response.user_id is not None
        assert response.username == "admin"

        # Vérifier que l'initialisation n'est plus requise
        assert self.auth_service.requires_initialization() is False

        # Tentative de seconde initialisation doit échouer
        request2 = InitAdminRequest(
            username="admin2",
            password="AdminPass123",
            password_confirm="AdminPass123"
        )
        with pytest.raises(AdminAlreadyInitializedError):
            self.auth_service.initialize_admin(request2)

    def test_journey_2_login_and_branch_machine_inspection(self):
        """
        Parcours 2 : Connexion, création branche, machine, inspection avec anomalies.
        """
        # 1. Initialiser l'admin
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin",
            password="AdminPass123",
            password_confirm="AdminPass123"
        ))

        # 2. Se connecter
        login_response = self.auth_service.login(LoginRequest(
            username="admin",
            password="AdminPass123"
        ))
        assert login_response.user_id is not None
        assert login_response.username == "admin"
        assert self.auth_service.current_user is not None

        # 3. Créer une branche
        branche = self.branche_service.create_branche(BrancheCreateRequest(nom="Production"))
        assert branche.id is not None
        assert branche.nom == "Production"

        # 4. Créer une machine rattachée à la branche
        machine = self.machine_service.create_machine(MachineCreateRequest(
            nom="Tour CNC 01",
            branche_id=branche.id,
            numero_serie="TCNC-001",
            modele="Fanuc Series 0i"
        ))
        assert machine.id is not None
        assert machine.nom == "Tour CNC 01"
        assert machine.branche_id == branche.id

        # 5. Créer une inspection avec plusieurs anomalies
        inspection_response = self.inspection_service.create_inspection(InspectionCreateRequest(
            date_inspection=date(2024, 1, 15),
            heure_inspection=time(10, 30),
            branche_id=branche.id,
            machine_id=machine.id,
            temps_estime_minutes=60,
            commentaire="Inspection mensuelle",
            anomalies=[
                AnomalieDTO(description="Fuite hydraulique", criticite="Majeur"),
                AnomalieDTO(description="Bruit anormal", criticite="Mineur"),
                AnomalieDTO(description="Vibration excessive", criticite="Critique"),
            ]
        ))
        assert inspection_response.id is not None
        assert len(inspection_response.anomalies) == 3
        assert inspection_response.max_criticite == "Critique"

        # 6. Consulter le détail de l'inspection
        detail = self.inspection_service.get_inspection(inspection_response.id)
        assert detail is not None
        assert len(detail.anomalies) == 3
        criticites = [a.criticite for a in detail.anomalies]
        assert "Critique" in criticites
        assert "Majeur" in criticites
        assert "Mineur" in criticites

        # 7. Recherche et filtrage dans l'historique
        # Filtrer par machine
        response_machine = self.inspection_service.list_inspections(machine_id=machine.id)
        assert len(response_machine.inspections) == 1
        assert response_machine.inspections[0].id == inspection_response.id

        # Filtrer par branche
        response_branche = self.inspection_service.list_inspections(branche_id=branche.id)
        assert len(response_branche.inspections) == 1

        # Filtrer par criticité
        response_critique = self.inspection_service.list_inspections(criticite="Critique")
        assert len(response_critique.inspections) == 1

        response_mineur = self.inspection_service.list_inspections(criticite="Mineur")
        assert len(response_mineur.inspections) == 1

        # 8. Consultation du tableau de bord (stats)
        stats = self.inspection_service.get_anomalies_stats()
        assert stats["Critique"] == 1
        assert stats["Majeur"] == 1
        assert stats["Mineur"] == 1
        assert stats.get("Information", 0) == 0

        total_inspections = self.inspection_service.count_inspections()
        assert total_inspections == 1

        # 9. Exportation Excel
        import tempfile
        import os
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            file_path = f.name

        try:
            export_result = self.export_service.export_inspections(file_path)
            assert export_result['success'] is True
            assert export_result['count'] == 1
            assert os.path.exists(file_path)

            # Vérifier que le fichier est lisible
            from openpyxl import load_workbook
            wb = load_workbook(file_path)
            ws = wb.active
            assert ws.max_row >= 4  # 3 lignes infos/filtres + 1 en-tête + 1 donnée
        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)

        # 10. Déconnexion
        self.auth_service.logout()
        assert self.auth_service.current_user is None

    def test_journey_3_inspection_modification_and_deletion(self):
        """
        Parcours 3 : Modification et suppression d'une inspection.
        """
        # Setup initial
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin",
            password="AdminPass123",
            password_confirm="AdminPass123"
        ))
        self.auth_service.login(LoginRequest(username="admin", password="AdminPass123"))

        branche = self.branche_service.create_branche(BrancheCreateRequest(nom="Maintenance"))
        machine = self.machine_service.create_machine(MachineCreateRequest(
            nom="Compresseur", branche_id=branche.id
        ))

        # Créer inspection initiale
        inspection = self.inspection_service.create_inspection(InspectionCreateRequest(
            date_inspection=date(2024, 2, 1),
            heure_inspection=time(9, 0),
            branche_id=branche.id,
            machine_id=machine.id,
            commentaire="Original",
            anomalies=[AnomalieDTO(description="Ancienne anomalie", criticite="Information")]
        ))

        # Modifier l'inspection - il faut récupérer l'existant et créer un update request complet
        existing = self.inspection_service.get_inspection(inspection.id)
        # Convertir AnomalieResponse en AnomalieDTO
        existing_anomalies_dto = [
            AnomalieDTO(description=a.description, criticite=a.criticite)
            for a in existing.anomalies
        ]
        updated = self.inspection_service.update_inspection(InspectionUpdateRequest(
            id=existing.id,
            date_inspection=existing.date_inspection,
            heure_inspection=existing.heure_inspection,
            branche_id=existing.branche_id,
            machine_id=existing.machine_id,
            commentaire="Modifié",
            temps_estime_minutes=90,
            anomalies=existing_anomalies_dto  # Garder les anomalies existantes
        ))
        assert updated.commentaire == "Modifié"
        assert updated.temps_estime_minutes == 90

        # Modifier les anomalies (remplacer)
        updated2 = self.inspection_service.update_inspection(InspectionUpdateRequest(
            id=existing.id,
            date_inspection=existing.date_inspection,
            heure_inspection=existing.heure_inspection,
            branche_id=existing.branche_id,
            machine_id=existing.machine_id,
            commentaire=updated.commentaire,
            temps_estime_minutes=updated.temps_estime_minutes,
            anomalies=[
                AnomalieDTO(description="Nouvelle anomalie 1", criticite="Critique"),
                AnomalieDTO(description="Nouvelle anomalie 2", criticite="Majeur"),
            ]
        ))
        assert len(updated2.anomalies) == 2
        assert updated2.max_criticite == "Critique"

        # Supprimer l'inspection
        deleted = self.inspection_service.delete_inspection(inspection.id)
        assert deleted is True

        # Vérifier que l'inspection n'existe plus
        detail = self.inspection_service.get_inspection(inspection.id)
        assert detail is None

        # Vérifier que les anomalies ont été supprimées en cascade
        response = self.inspection_service.list_inspections()
        assert len(response.inspections) == 0

    def test_journey_4_multiple_branches_machines_inspections(self):
        """
        Parcours 4 : Plusieurs branches, machines et inspections avec statistiques.
        """
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin",
            password="AdminPass123",
            password_confirm="AdminPass123"
        ))
        self.auth_service.login(LoginRequest(username="admin", password="AdminPass123"))

        # Créer 2 branches
        branche1 = self.branche_service.create_branche(BrancheCreateRequest(nom="Production"))
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Qualité"))

        # Créer 2 machines par branche
        machine1a = self.machine_service.create_machine(MachineCreateRequest(nom="Machine P1", branche_id=branche1.id))
        machine1b = self.machine_service.create_machine(MachineCreateRequest(nom="Machine P2", branche_id=branche1.id))
        machine2a = self.machine_service.create_machine(MachineCreateRequest(nom="Machine Q1", branche_id=branche2.id))
        machine2b = self.machine_service.create_machine(MachineCreateRequest(nom="Machine Q2", branche_id=branche2.id))

        # Créer des inspections
        # Branche 1: 3 inspections
        self.inspection_service.create_inspection(InspectionCreateRequest(
            date_inspection=date(2024, 1, 10), heure_inspection=time(8, 0),
            branche_id=branche1.id, machine_id=machine1a.id,
            anomalies=[AnomalieDTO(description="A1", criticite="Critique")]
        ))
        self.inspection_service.create_inspection(InspectionCreateRequest(
            date_inspection=date(2024, 1, 11), heure_inspection=time(9, 0),
            branche_id=branche1.id, machine_id=machine1a.id,
            anomalies=[AnomalieDTO(description="A2", criticite="Majeur")]
        ))
        self.inspection_service.create_inspection(InspectionCreateRequest(
            date_inspection=date(2024, 1, 12), heure_inspection=time(10, 0),
            branche_id=branche1.id, machine_id=machine1b.id,
            anomalies=[AnomalieDTO(description="A3", criticite="Mineur")]
        ))

        # Branche 2: 2 inspections
        self.inspection_service.create_inspection(InspectionCreateRequest(
            date_inspection=date(2024, 1, 13), heure_inspection=time(8, 0),
            branche_id=branche2.id, machine_id=machine2a.id,
            anomalies=[AnomalieDTO(description="B1", criticite="Information")]
        ))
        self.inspection_service.create_inspection(InspectionCreateRequest(
            date_inspection=date(2024, 1, 14), heure_inspection=time(9, 0),
            branche_id=branche2.id, machine_id=machine2b.id,
            anomalies=[
                AnomalieDTO(description="B2", criticite="Critique"),
                AnomalieDTO(description="B3", criticite="Critique"),
            ]
        ))

        # Vérifier les stats globales
        assert self.inspection_service.count_inspections() == 5

        anomalies_stats = self.inspection_service.get_anomalies_stats()
        assert anomalies_stats["Critique"] == 3  # A1, B2, B3
        assert anomalies_stats["Majeur"] == 1   # A2
        assert anomalies_stats["Mineur"] == 1   # A3
        assert anomalies_stats["Information"] == 1  # B1

        # Vérifier inspections par branche
        by_branche = self.inspection_service.get_inspections_stats_by_branche()
        assert by_branche["Production"] == 3
        assert by_branche["Qualité"] == 2

        # Vérifier top machines par anomalies
        top_machines = self.inspection_service.get_top_machines_by_anomalies(10)
        # Machine2b a 2 anomalies (B2, B3)
        # Machine1a a 2 anomalies (A1, A2)
        # Machine1b a 1 anomalie (A3)
        # Machine2a a 1 anomalie (B1)
        assert len(top_machines) == 4

    def test_journey_5_invalid_login_and_error_handling(self):
        """
        Parcours 5 : Gestion des erreurs - connexion invalide, données invalides.
        """
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin",
            password="AdminPass123",
            password_confirm="AdminPass123"
        ))

        # Tentative de connexion avec mauvais mot de passe
        with pytest.raises(InvalidCredentialsError):
            self.auth_service.login(LoginRequest(
                username="admin",
                password="WrongPassword"
            ))

        # Tentative de connexion avec utilisateur inexistant
        with pytest.raises(InvalidCredentialsError):
            self.auth_service.login(LoginRequest(
                username="nonexistent",
                password="AdminPass123"
            ))

        # Connexion valide
        login_ok = self.auth_service.login(LoginRequest(
            username="admin",
            password="AdminPass123"
        ))
        assert login_ok.user_id is not None

        # Tentative de créer une branche avec nom vide
        with pytest.raises(Exception) as exc_info:
            self.branche_service.create_branche(BrancheCreateRequest(nom=""))
        assert "nom" in str(exc_info.value).lower()

        # Tentative de créer une machine avec branche inexistante
        with pytest.raises(Exception) as exc_info:
            self.machine_service.create_machine(MachineCreateRequest(
                nom="Test", branche_id=9999
            ))
        assert "branche" in str(exc_info.value).lower()

        # Tentative de créer une inspection avec machine inexistante
        branche = self.branche_service.create_branche(BrancheCreateRequest(nom="Test"))
        with pytest.raises(MachineNotFoundError):
            self.inspection_service.create_inspection(InspectionCreateRequest(
                date_inspection=date(2024, 1, 15),
                heure_inspection=time(10, 0),
                branche_id=branche.id,
                machine_id=9999,
                anomalies=[AnomalieDTO(description="Test", criticite="Mineur")]
            ))

        # Tentative de créer une inspection avec criticité invalide
        machine = self.machine_service.create_machine(MachineCreateRequest(
            nom="Test Machine", branche_id=branche.id
        ))
        with pytest.raises(InvalidCriticiteError):
            self.inspection_service.create_inspection(InspectionCreateRequest(
                date_inspection=date(2024, 1, 15),
                heure_inspection=time(10, 0),
                branche_id=branche.id,
                machine_id=machine.id,
                anomalies=[AnomalieDTO(description="Test", criticite="Invalide")]
            ))


class TestErrorHandling:
    """Tests de gestion des erreurs et cas limites."""

    def setup_method(self):
        reset_test_database()
        self._shared_session = get_test_session_factory()()
        self._session_factory = make_session_factory(self._shared_session)

        self.auth_service = AuthService(session_factory=self._session_factory)
        self.branche_service = BrancheService(session_factory=self._session_factory)
        self.machine_service = MachineService(session_factory=self._session_factory)
        self.inspection_service = InspectionService(session_factory=self._session_factory)

    def teardown_method(self):
        self._shared_session.close()

    def test_duplicate_branche_name_raises(self):
        """Tentative de créer deux branches avec le même nom."""
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin", password="AdminPass123", password_confirm="AdminPass123"
        ))
        self.auth_service.login(LoginRequest(username="admin", password="AdminPass123"))

        self.branche_service.create_branche(BrancheCreateRequest(nom="Test"))

        with pytest.raises(BrancheAlreadyExistsError):
            self.branche_service.create_branche(BrancheCreateRequest(nom="Test"))

    def test_duplicate_machine_name_in_same_branche_raises(self):
        """Tentative de créer deux machines avec le même nom dans la même branche."""
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin", password="AdminPass123", password_confirm="AdminPass123"
        ))
        self.auth_service.login(LoginRequest(username="admin", password="AdminPass123"))

        branche = self.branche_service.create_branche(BrancheCreateRequest(nom="Test"))
        self.machine_service.create_machine(MachineCreateRequest(nom="Machine", branche_id=branche.id))

        with pytest.raises(MachineAlreadyExistsError):
            self.machine_service.create_machine(MachineCreateRequest(nom="Machine", branche_id=branche.id))

    def test_same_machine_name_in_different_branche_ok(self):
        """Même nom de machine autorisé dans des branches différentes."""
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin", password="AdminPass123", password_confirm="AdminPass123"
        ))
        self.auth_service.login(LoginRequest(username="admin", password="AdminPass123"))

        branche1 = self.branche_service.create_branche(BrancheCreateRequest(nom="Branche 1"))
        branche2 = self.branche_service.create_branche(BrancheCreateRequest(nom="Branche 2"))

        self.machine_service.create_machine(MachineCreateRequest(nom="Machine", branche_id=branche1.id))
        machine2 = self.machine_service.create_machine(MachineCreateRequest(nom="Machine", branche_id=branche2.id))
        assert machine2.id is not None

    def test_delete_branche_with_machines_raises(self):
        """Suppression d'une branche qui a des machines doit échouer."""
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin", password="AdminPass123", password_confirm="AdminPass123"
        ))
        self.auth_service.login(LoginRequest(username="admin", password="AdminPass123"))

        branche = self.branche_service.create_branche(BrancheCreateRequest(nom="Avec Machines"))
        self.machine_service.create_machine(MachineCreateRequest(nom="Machine", branche_id=branche.id))

        with pytest.raises(Exception) as exc_info:
            self.branche_service.delete_branche(branche.id)
        assert "machine" in str(exc_info.value).lower() or "référence" in str(exc_info.value).lower()

    def test_delete_machine_with_inspections_raises(self):
        """Suppression d'une machine qui a des inspections doit échouer."""
        self.auth_service.initialize_admin(InitAdminRequest(
            username="admin", password="AdminPass123", password_confirm="AdminPass123"
        ))
        self.auth_service.login(LoginRequest(username="admin", password="AdminPass123"))

        branche = self.branche_service.create_branche(BrancheCreateRequest(nom="Test"))
        machine = self.machine_service.create_machine(MachineCreateRequest(nom="Machine", branche_id=branche.id))

        from datetime import date, time
        self.inspection_service.create_inspection(InspectionCreateRequest(
            date_inspection=date(2024, 1, 15), heure_inspection=time(10, 0),
            branche_id=branche.id, machine_id=machine.id,
            anomalies=[]
        ))

        with pytest.raises(Exception) as exc_info:
            self.machine_service.delete_machine(machine.id)
        assert "inspection" in str(exc_info.value).lower() or "référence" in str(exc_info.value).lower()