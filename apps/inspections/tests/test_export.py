"""
Tests pour l'export Excel de l'application inspections.
"""

from datetime import date, time
from io import BytesIO

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from openpyxl import load_workbook

from apps.branches.models import Branch
from apps.inspections.export import (
    create_inspections_workbook,
    export_inspections_to_excel,
    sanitize_cell_value,
)
from apps.inspections.models import Inspection
from apps.machines.models import Machine

User = get_user_model()


class ExportSanitizeTests(TestCase):
    """Tests pour la fonction de sanitization des cellules."""

    def test_sanitize_normal_text(self):
        """Texte normal non modifié."""
        self.assertEqual(sanitize_cell_value('Texte normal'), 'Texte normal')
        self.assertEqual(sanitize_cell_value(''), '')
        self.assertEqual(sanitize_cell_value(None), '')

    def test_sanitize_formula_injection_equal(self):
        """Neutralise les formules commençant par =."""
        self.assertEqual(sanitize_cell_value('=SUM(A1:A10)'), "'=SUM(A1:A10)")
        self.assertEqual(sanitize_cell_value('=1+1'), "'=1+1")

    def test_sanitize_formula_injection_plus(self):
        """Neutralise les formules commençant par +."""
        self.assertEqual(sanitize_cell_value('+A1'), "'+A1")

    def test_sanitize_formula_injection_minus(self):
        """Neutralise les formules commençant par -."""
        self.assertEqual(sanitize_cell_value('-A1'), "'-A1")

    def test_sanitize_formula_injection_at(self):
        """Neutralise les formules commençant par @."""
        self.assertEqual(sanitize_cell_value('@SUM(A1:A10)'), "'@SUM(A1:A10)")

    def test_sanitize_numbers_not_affected(self):
        """Les nombres ne sont pas affectés."""
        self.assertEqual(sanitize_cell_value('123'), '123')
        self.assertEqual(sanitize_cell_value(123), '123')
        self.assertEqual(sanitize_cell_value(12.5), '12.5')


class ExportWorkbookTests(TestCase):
    """Tests pour la création du classeur Excel."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.branch1 = Branch.objects.create(name='Production', description='Usine principale')
        self.branch2 = Branch.objects.create(name='Maintenance')

        self.machine1 = Machine.objects.create(
            name='Tour CNC',
            reference='MCH-001',
            branch=self.branch1,
            description='Tour à commande numérique',
        )
        self.machine2 = Machine.objects.create(
            name='Presse', reference='MCH-002', branch=self.branch1
        )
        self.machine3 = Machine.objects.create(
            name='Chariot', reference='MCH-003', branch=self.branch2, description='Chariot 3T'
        )

        # Inspections - créées dans un ordre, mais le queryset les ordonne par date décroissante
        # 2024-01-15 10:30 - sans anomalie
        self.insp1 = Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='',
            criticality='',
            created_by=self.user,
        )
        # 2024-01-15 09:00 - HIGH
        self.insp2 = Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(9, 0),
            anomaly='Usure anormale',
            criticality='HIGH',
            estimated_intervention_minutes=120,
            comment='Intervention planifiée',
            created_by=self.user,
        )
        # 2024-01-16 14:00 - CRITICAL
        self.insp3 = Inspection.objects.create(
            machine=self.machine2,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            anomaly='Fuite',
            criticality='CRITICAL',
            estimated_intervention_minutes=60,
            created_by=self.user,
        )
        # 2024-02-01 11:00 - MEDIUM
        self.insp4 = Inspection.objects.create(
            machine=self.machine3,
            inspection_date=date(2024, 2, 1),
            inspection_time=time(11, 0),
            anomaly='Vibration',
            criticality='MEDIUM',
            estimated_intervention_minutes=90,
            created_by=self.user,
        )

    def test_create_workbook_basic(self):
        """Création basique du classeur."""
        wb = create_inspections_workbook()
        self.assertEqual(wb.active.title, 'Inspections')

        ws = wb.active
        # Vérifier les en-têtes
        headers = [ws.cell(row=1, column=col).value for col in range(1, 12)]
        expected_headers = [
            'Machine',
            'Référence machine',
            'Branche',
            'Date inspection',
            'Heure inspection',
            'Anomalie',
            'Criticité',
            'Temps estimé (min)',
            'Commentaire',
            'Créé par',
            'Créé le',
        ]
        self.assertEqual(headers, expected_headers)

        # Vérifier le nombre de lignes (1 en-tête + 4 inspections)
        self.assertEqual(ws.max_row, 5)

    def test_workbook_data_content(self):
        """Vérifier le contenu des données."""
        wb = create_inspections_workbook()
        ws = wb.active

        # Le queryset ordonne par -inspection_date, -inspection_time, -created_at
        # Ordre attendu :
        # 1. 2024-02-01 11:00 (MEDIUM) - "Chariot" (insp4)
        # 2. 2024-01-16 14:00 (CRITICAL) - "Presse" (insp3)
        # 3. 2024-01-15 10:30 (sans anomalie) - "Tour CNC" (insp1)
        # 4. 2024-01-15 09:00 (HIGH) - "Tour CNC" (insp2)

        # Ligne 2 : insp4 - MEDIUM, 2024-02-01
        self.assertEqual(ws.cell(row=2, column=1).value, 'Chariot')
        self.assertEqual(ws.cell(row=2, column=2).value, 'MCH-003')
        self.assertEqual(ws.cell(row=2, column=3).value, 'Maintenance')
        self.assertEqual(ws.cell(row=2, column=6).value, 'Vibration')
        self.assertEqual(ws.cell(row=2, column=7).value, 'Moyenne')
        self.assertEqual(ws.cell(row=2, column=8).value, 90)

        # Ligne 3 : insp3 - CRITICAL, 2024-01-16
        self.assertEqual(ws.cell(row=3, column=1).value, 'Presse')
        self.assertEqual(ws.cell(row=3, column=2).value, 'MCH-002')
        self.assertEqual(ws.cell(row=3, column=3).value, 'Production')
        self.assertEqual(ws.cell(row=3, column=6).value, 'Fuite')
        self.assertEqual(ws.cell(row=3, column=7).value, 'Critique')
        self.assertEqual(ws.cell(row=3, column=8).value, 60)

        # Ligne 4 : insp1 - sans anomalie, 2024-01-15 10:30
        self.assertEqual(ws.cell(row=4, column=1).value, 'Tour CNC')
        self.assertEqual(ws.cell(row=4, column=2).value, 'MCH-001')
        self.assertEqual(ws.cell(row=4, column=3).value, 'Production')
        self.assertEqual(ws.cell(row=4, column=6).value, '')  # Pas d'anomalie
        self.assertEqual(ws.cell(row=4, column=7).value, '')  # Pas de criticité

        # Ligne 5 : insp2 - HIGH, 2024-01-15 09:00
        self.assertEqual(ws.cell(row=5, column=1).value, 'Tour CNC')
        self.assertEqual(ws.cell(row=5, column=6).value, 'Usure anormale')
        self.assertEqual(ws.cell(row=5, column=7).value, 'Élevée')  # get_criticality_display()
        self.assertEqual(ws.cell(row=5, column=8).value, 120)
        self.assertEqual(ws.cell(row=5, column=9).value, 'Intervention planifiée')

    def test_workbook_styles_applied(self):
        """Vérifier que les styles sont appliqués."""
        wb = create_inspections_workbook()
        ws = wb.active

        # En-têtes : police blanche, fond bleu, centré
        for col in range(1, 12):
            cell = ws.cell(row=1, column=col)
            self.assertTrue(cell.font.bold)
            self.assertEqual(cell.font.color.rgb, 'FFFFFFFF')  # Blanc
            self.assertEqual(cell.fill.start_color.rgb, 'FF2F5496')  # Bleu
            self.assertEqual(cell.alignment.horizontal, 'center')

        # Données : bordures
        cell = ws.cell(row=2, column=1)
        self.assertIsNotNone(cell.border.left.style)

    def test_workbook_criticality_conditional_formatting(self):
        """Vérifier la mise en forme conditionnelle sur la criticité."""
        wb = create_inspections_workbook()
        ws = wb.active

        # Ligne 2 : MEDIUM (insp4) -> fond jaune clair
        cell = ws.cell(row=2, column=7)
        self.assertEqual(cell.fill.start_color.rgb, 'FFFFEB9C')
        self.assertEqual(cell.font.color.rgb, 'FF9C6500')

        # Ligne 3 : CRITICAL (insp3) -> fond rouge foncé, police blanche
        cell = ws.cell(row=3, column=7)
        self.assertEqual(cell.fill.start_color.rgb, 'FFFF0000')
        self.assertEqual(cell.font.color.rgb, 'FFFFFFFF')

        # Ligne 5 : HIGH (insp2) -> fond rouge clair, police rouge foncé
        cell = ws.cell(row=5, column=7)
        self.assertEqual(cell.fill.start_color.rgb, 'FFFFC7CE')
        self.assertEqual(cell.font.color.rgb, 'FF9C0006')

        # Ligne 4 : sans criticité (insp1) -> pas de mise en forme spéciale
        cell = ws.cell(row=4, column=7)
        self.assertEqual(cell.value, '')

    def test_workbook_frozen_header(self):
        """Vérifier que la ligne d'en-tête est gelée."""
        wb = create_inspections_workbook()
        ws = wb.active
        self.assertEqual(ws.freeze_panes, 'A2')

    def test_workbook_auto_filter(self):
        """Vérifier que les filtres automatiques sont activés."""
        wb = create_inspections_workbook()
        ws = wb.active
        self.assertEqual(ws.auto_filter.ref, 'A1:K5')

    def test_workbook_column_widths(self):
        """Vérifier que les largeurs de colonnes sont ajustées."""
        wb = create_inspections_workbook()
        ws = wb.active
        for col in range(1, 12):
            col_letter = ws.cell(row=1, column=col).column_letter
            width = ws.column_dimensions[col_letter].width
            self.assertGreaterEqual(width, 10)
            self.assertLessEqual(width, 50)

    def test_export_with_filters(self):
        """Test d'export avec filtres."""
        # Filtre par branche
        wb = create_inspections_workbook({'branch': self.branch1.pk})
        ws = wb.active
        self.assertEqual(ws.max_row, 4)  # 1 en-tête + 3 inspections (branch1)

        # Filtre par criticité
        wb = create_inspections_workbook({'criticality': 'CRITICAL'})
        ws = wb.active
        self.assertEqual(ws.max_row, 2)  # 1 en-tête + 1 inspection

        # Filtre par date
        wb = create_inspections_workbook({'date_from': date(2024, 2, 1)})
        ws = wb.active
        self.assertEqual(ws.max_row, 2)  # 1 en-tête + 1 inspection

    def test_export_bytes(self):
        """Test de la fonction export_inspections_to_excel."""
        data = export_inspections_to_excel()
        self.assertIsInstance(data, bytes)
        self.assertGreater(len(data), 0)

        # Vérifier que c'est un fichier Excel valide
        wb = load_workbook(BytesIO(data))
        self.assertEqual(wb.active.title, 'Inspections')
        self.assertEqual(wb.active.max_row, 5)

    def test_sanitize_in_export(self):
        """Test que la sanitization est appliquée dans l'export."""
        # Créer une inspection avec une anomalie ressemblant à une formule (date récente pour être en première ligne)
        Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 2, 15),
            inspection_time=time(12, 0),
            anomaly='=DANGEROUS()',
            criticality='HIGH',
            created_by=self.user,
        )

        wb = create_inspections_workbook()
        ws = wb.active
        # La première ligne de données (row=2) devrait avoir l'anomalie sanitizée
        anomaly_cell = ws.cell(row=2, column=6)
        self.assertEqual(anomaly_cell.value, "'=DANGEROUS()")

        # Test aussi pour le commentaire
        Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 2, 16),
            inspection_time=time(12, 0),
            anomaly='Test',
            criticality='LOW',
            comment='=MALICIOUS()',
            created_by=self.user,
        )

        wb = create_inspections_workbook()
        ws = wb.active
        comment_cell = ws.cell(row=2, column=9)
        self.assertEqual(comment_cell.value, "'=MALICIOUS()")


class ExportViewTests(TestCase):
    """Tests pour la vue d'export Excel."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.export_url = reverse('inspections:inspection_export_excel')

        self.branch = Branch.objects.create(name='Production')
        self.machine = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch
        )
        Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Test',
            criticality='HIGH',
            created_by=self.user,
        )

    def test_export_view_accessible(self):
        """La vue d'export est accessible."""
        response = self.client.get(self.export_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Content-Type'],
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        self.assertIn(
            'attachment; filename="inspections_export.xlsx"', response['Content-Disposition']
        )

    def test_export_view_returns_excel(self):
        """La vue retourne un fichier Excel valide."""
        response = self.client.get(self.export_url)
        content = response.content
        self.assertGreater(len(content), 0)

        wb = load_workbook(BytesIO(content))
        self.assertEqual(wb.active.title, 'Inspections')
        self.assertEqual(wb.active.max_row, 2)  # 1 en-tête + 1 inspection

    def test_export_view_with_filters(self):
        """La vue d'export respecte les filtres."""
        # Créer une deuxième machine/branche
        branch2 = Branch.objects.create(name='Maintenance')
        machine2 = Machine.objects.create(name='Presse', reference='MCH-002', branch=branch2)
        Inspection.objects.create(
            machine=machine2,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            anomaly='Autre',
            criticality='LOW',
            created_by=self.user,
        )

        # Export filtré par branche
        response = self.client.get(self.export_url, {'branch': self.branch.pk})
        wb = load_workbook(BytesIO(response.content))
        self.assertEqual(wb.active.max_row, 2)  # 1 en-tête + 1 inspection (branch1)

    def test_export_view_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.export_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.export_url}')

    def test_export_sanitizes_formulas(self):
        """L'export sanitize les formules potentielles."""
        Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 2, 15),
            inspection_time=time(12, 0),
            anomaly='=CMD()',
            criticality='HIGH',
            comment='+INJECTION',
            created_by=self.user,
        )

        response = self.client.get(self.export_url)
        wb = load_workbook(BytesIO(response.content))
        ws = wb.active

        # La nouvelle inspection étant la plus récente, elle est en première ligne de données (row=2)
        anomaly_cell = ws.cell(row=2, column=6)  # Anomalie
        self.assertEqual(anomaly_cell.value, "'=CMD()")

        comment_cell = ws.cell(row=2, column=9)  # Commentaire
        self.assertEqual(comment_cell.value, "'+INJECTION")
