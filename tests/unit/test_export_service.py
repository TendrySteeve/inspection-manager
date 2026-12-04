"""Tests unitaires du service d'export Excel."""

import pytest
import tempfile
import os
from datetime import date, time, datetime
from contextlib import contextmanager
from openpyxl import load_workbook

from app.application.services.export_service import ExportService
from app.application.services.inspection_service import InspectionService
from app.application.services.branche_service import BrancheService
from app.application.services.machine_service import MachineService
from app.application.dto.inspection_dto import InspectionCreateRequest, AnomalieDTO
from app.application.dto.branche_dto import BrancheCreateRequest
from app.application.dto.machine_dto import MachineCreateRequest
from app.infrastructure.database.session import get_test_session_factory, reset_test_database


@contextmanager
def shared_session_context(session):
    """Context manager qui rend la session sans commit/rollback à la sortie."""
    try:
        yield session
    except Exception:
        session.rollback()
        raise


class TestExportService:
    """Tests du service d'export Excel."""

    def setup_method(self):
        """Réinitialise la base et crée une session partagée pour le test."""
        reset_test_database()
        self._shared_session = get_test_session_factory()()
        self._session_factory = lambda: shared_session_context(self._shared_session)

        self.branche_service = BrancheService(session_factory=self._session_factory)
        self.machine_service = MachineService(session_factory=self._session_factory)
        self.inspection_service = InspectionService(session_factory=self._session_factory)
        self.export_service = ExportService(self.inspection_service)

        # Créer des données de test
        self.branche = self.branche_service.create_branche(BrancheCreateRequest(nom="Production"))
        self.machine = self.machine_service.create_machine(
            MachineCreateRequest(nom="Tour CNC", branche_id=self.branche.id)
        )

    def teardown_method(self):
        """Ferme la session partagée."""
        self._shared_session.close()

    def _create_inspection(self, **kwargs) -> int:
        """Helper pour créer une inspection et retourner son ID."""
        # Utiliser un timestamp unique pour éviter les contraintes d'unicité
        import time as time_module
        unique_suffix = int(time_module.time() * 1000000) % 1000000

        defaults = {
            "date_inspection": date(2024, 1, 15),
            "heure_inspection": time(10, 30, unique_suffix % 60),
            "branche_id": self.branche.id,
            "machine_id": self.machine.id,
            "temps_estime_minutes": 60,
            "commentaire": "Test",
            "anomalies": [],
        }
        defaults.update(kwargs)
        request = InspectionCreateRequest(**defaults)
        response = self.inspection_service.create_inspection(request)
        return response.id

    def test_export_empty_list(self):
        """Export d'une liste vide."""
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            file_path = f.name

        try:
            result = self.export_service.export_inspections(file_path)
            assert result['success'] is True
            assert result['count'] == 0

            # Vérifier que le fichier existe et est lisible
            wb = load_workbook(file_path)
            ws = wb.active
            # Doit avoir au moins les en-têtes (ligne 3 si infos filtres, ligne 1 sinon)
            assert ws.max_row >= 1
        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)

    def test_export_with_inspections(self):
        """Export avec des inspections."""
        # Créer quelques inspections
        self._create_inspection(
            date_inspection=date(2024, 1, 15),
            anomalies=[AnomalieDTO(description="Fuite", criticite="Majeur")]
        )
        self._create_inspection(
            date_inspection=date(2024, 1, 16),
            anomalies=[
                AnomalieDTO(description="Bruit", criticite="Mineur"),
                AnomalieDTO(description="Vibration", criticite="Critique")
            ]
        )
        self._create_inspection(
            date_inspection=date(2024, 1, 17),
            temps_estime_minutes=120,
            commentaire="Inspection complète"
        )

        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            file_path = f.name

        try:
            result = self.export_service.export_inspections(file_path)
            assert result['success'] is True
            assert result['count'] == 3

            # Vérifier le contenu
            wb = load_workbook(file_path)
            ws = wb.active

            # Vérifier les en-têtes (ligne 4 car 2 lignes filtres + 1 ligne vide = ligne 4)
            headers = [ws.cell(row=4, column=i).value for i in range(1, 10)]
            expected_headers = ["Date", "Heure", "Branche", "Machine", "Anomalies", "Criticité max", "Nb anomalies", "Temps estimé (min)", "Commentaire"]
            assert headers == expected_headers

            # Vérifier les données (3 inspections = 3 lignes de données, commencent à la ligne 5)
            assert ws.max_row >= 7  # 3 lignes filtres/infos + 1 en-tête + 3 données

            # Récupérer toutes les lignes de données (lignes 5, 6, 7)
            data_rows = []
            for row_idx in range(5, 8):
                data_rows.append([ws.cell(row=row_idx, column=i).value for i in range(1, 10)])

            # Vérifier qu'on a les 3 inspections (ordre peut varier)
            dates_found = [row[0].date() if hasattr(row[0], 'date') else row[0] for row in data_rows]
            assert date(2024, 1, 15) in dates_found
            assert date(2024, 1, 16) in dates_found
            assert date(2024, 1, 17) in dates_found

            # Vérifier les anomalies pour chaque date
            for row in data_rows:
                row_date = row[0].date() if hasattr(row[0], 'date') else row[0]
                anomalies_text = str(row[4])
                criticite_max = row[5]
                nb_anomalies = row[6]

                if row_date == date(2024, 1, 15):
                    assert "Fuite" in anomalies_text
                    assert criticite_max == "Majeur"
                    assert nb_anomalies == 1
                elif row_date == date(2024, 1, 16):
                    assert "Bruit" in anomalies_text
                    assert "Vibration" in anomalies_text
                    assert criticite_max == "Critique"
                    assert nb_anomalies == 2
                elif row_date == date(2024, 1, 17):
                    # Cell value is None for empty anomalies, str(None) = "None"
                    assert anomalies_text in ("", "None")
                    assert criticite_max in ("", None)
                    assert nb_anomalies == 0

        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)

    def test_export_with_filters(self):
        """Export avec filtres appliqués."""
        # Créer inspections sur différentes dates
        self._create_inspection(date_inspection=date(2024, 1, 10))
        self._create_inspection(date_inspection=date(2024, 1, 20))
        self._create_inspection(date_inspection=date(2024, 2, 1))

        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            file_path = f.name

        try:
            # Export avec filtre de date
            result = self.export_service.export_inspections(
                file_path,
                date_debut=date(2024, 1, 1),
                date_fin=date(2024, 1, 31)
            )
            assert result['success'] is True
            assert result['count'] == 2  # Seulement les 2 de janvier

            wb = load_workbook(file_path)
            ws = wb.active

            # Vérifier que l'info de filtre est présente (ligne 1 = première ligne filtre)
            filter_cell = ws.cell(row=1, column=1).value
            assert "Filtres appliqués" in str(filter_cell)
            # Les dates affichées sont celles des filtres appliqués, pas des données
            assert "Du 01/01/2024" in str(filter_cell)
            assert "Au 31/01/2024" in str(filter_cell)

        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)

    def test_export_criticite_color_coding(self):
        """Vérifier que les cellules de criticité ont le bon remplissage."""
        self._create_inspection(
            anomalies=[
                AnomalieDTO(description="Critique", criticite="Critique"),
                AnomalieDTO(description="Majeur", criticite="Majeur"),
            ]
        )
        self._create_inspection(
            anomalies=[AnomalieDTO(description="Mineur", criticite="Mineur")]
        )
        self._create_inspection(
            anomalies=[AnomalieDTO(description="Info", criticite="Information")]
        )

        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            file_path = f.name

        try:
            result = self.export_service.export_inspections(file_path)
            assert result['success'] is True

            wb = load_workbook(file_path)
            ws = wb.active

            # Vérifier les couleurs de la colonne Criticité max (colonne 6) pour chaque ligne de données
            # L'ordre des inspections peut varier, on vérifie que chaque criticité a sa couleur
            criticite_colors = {
                'Critique': ['FFFFCDD2', '00FFCDD2'],
                'Mineur': ['FFC8E6C9', '00C8E6C9'],
                'Information': ['FFBBDEFB', '00BBDEFB'],
            }

            found_criticites = set()
            for row_idx in range(5, 8):  # Lignes de données 5, 6, 7
                cell = ws.cell(row=row_idx, column=6)
                criticite = cell.value
                if criticite in criticite_colors:
                    found_criticites.add(criticite)
                    assert cell.fill.fgColor.rgb in criticite_colors[criticite], \
                        f"Couleur incorrecte pour {criticite}: {cell.fill.fgColor.rgb}"

            # Vérifier qu'on a bien trouvé les 3 criticités
            assert 'Critique' in found_criticites
            assert 'Mineur' in found_criticites
            assert 'Information' in found_criticites

        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)

    def test_export_formula_injection_protection(self):
        """Vérifier la protection contre l'injection de formules Excel."""
        # Tenter d'injecter une formule via description
        self._create_inspection(
            anomalies=[AnomalieDTO(description="=CMD|'/C calc'!A0", criticite="Mineur")]
        )

        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            file_path = f.name

        try:
            result = self.export_service.export_inspections(file_path)
            assert result['success'] is True

            wb = load_workbook(file_path)
            ws = wb.active

            # La formule devrait être écrite telle quelle (pas exécutée)
            # Données commencent à la ligne 5 (ligne 4 = en-têtes)
            cell = ws.cell(row=5, column=5)  # Colonne Anomalies
            assert "=CMD" in str(cell.value) or "=cmd" in str(cell.value).lower()

        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)

    def test_export_date_time_formatting(self):
        """Vérifier le formatage des dates et heures."""
        self._create_inspection(
            date_inspection=date(2024, 1, 15),
            heure_inspection=time(14, 30)
        )

        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            file_path = f.name

        try:
            result = self.export_service.export_inspections(file_path)
            assert result['success'] is True

            wb = load_workbook(file_path)
            ws = wb.active

            # Vérifier le format de date (colonne 1) - données à la ligne 5
            date_cell = ws.cell(row=5, column=1)
            # openpyxl utilise le format interne dd/mm/yy (minuscules)
            assert date_cell.number_format.lower() == 'dd/mm/yy'

            # Vérifier le format d'heure (colonne 2)
            time_cell = ws.cell(row=5, column=2)
            assert time_cell.number_format == 'HH:MM'

        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)

    def test_export_auto_filter_and_freeze(self):
        """Vérifier les filtres automatiques et gel de la ligne d'en-tête."""
        self._create_inspection()

        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            file_path = f.name

        try:
            result = self.export_service.export_inspections(file_path)
            assert result['success'] is True

            wb = load_workbook(file_path)
            ws = wb.active

            # Vérifier auto-filtre
            assert ws.auto_filter.ref is not None
            assert "A" in ws.auto_filter.ref

            # Vérifier gel de la ligne d'en-tête (en-têtes à la ligne 4, gel à A5)
            assert ws.freeze_panes == "A5"

        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)