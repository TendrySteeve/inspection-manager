"""
Tests pour les sélecteurs de l'application inspections.
"""

from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.branches.models import Branch
from apps.inspections.models import Inspection
from apps.inspections.selectors import inspection_get, inspection_list, inspection_stats
from apps.machines.models import Machine

User = get_user_model()


class InspectionSelectorTests(TestCase):
    """Tests pour les sélecteurs d'inspections."""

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

        self.inspection1 = Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='',
            criticality='',
            created_by=self.user,
        )
        self.inspection2 = Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            anomaly='Usure anormale',
            criticality='HIGH',
            estimated_intervention_minutes=120,
            created_by=self.user,
        )
        self.inspection3 = Inspection.objects.create(
            machine=self.machine2,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(9, 0),
            anomaly='Fuite',
            criticality='CRITICAL',
            estimated_intervention_minutes=60,
            created_by=self.user,
        )
        self.inspection4 = Inspection.objects.create(
            machine=self.machine3,
            inspection_date=date(2024, 2, 1),
            inspection_time=time(11, 0),
            anomaly='Vibration',
            criticality='MEDIUM',
            estimated_intervention_minutes=90,
            created_by=self.user,
        )

    def test_inspection_list_selector(self):
        """inspection_list retourne toutes les inspections ordonnées."""
        inspections = inspection_list()
        self.assertEqual(inspections.count(), 4)
        # Ordonnancement : date décroissante, heure décroissante
        dates = list(inspections.values_list('inspection_date', flat=True))
        self.assertEqual(dates[0], date(2024, 2, 1))
        self.assertEqual(dates[1], date(2024, 1, 16))
        self.assertEqual(dates[2], date(2024, 1, 15))
        self.assertEqual(dates[3], date(2024, 1, 15))

    def test_inspection_list_selector_with_machine_filter(self):
        """inspection_list avec filtre machine."""
        inspections = inspection_list({'machine': self.machine1.pk})
        self.assertEqual(inspections.count(), 2)
        for insp in inspections:
            self.assertEqual(insp.machine, self.machine1)

    def test_inspection_list_selector_with_branch_filter(self):
        """inspection_list avec filtre branche."""
        inspections = inspection_list({'branch': self.branch1.pk})
        self.assertEqual(inspections.count(), 3)
        for insp in inspections:
            self.assertEqual(insp.machine.branch, self.branch1)

    def test_inspection_list_selector_with_date_from(self):
        """inspection_list avec date de début."""
        inspections = inspection_list({'date_from': date(2024, 1, 16)})
        self.assertEqual(inspections.count(), 2)
        for insp in inspections:
            self.assertGreaterEqual(insp.inspection_date, date(2024, 1, 16))

    def test_inspection_list_selector_with_date_to(self):
        """inspection_list avec date de fin."""
        inspections = inspection_list({'date_to': date(2024, 1, 15)})
        self.assertEqual(inspections.count(), 2)
        for insp in inspections:
            self.assertLessEqual(insp.inspection_date, date(2024, 1, 15))

    def test_inspection_list_selector_with_date_range(self):
        """inspection_list avec plage de dates."""
        inspections = inspection_list(
            {'date_from': date(2024, 1, 15), 'date_to': date(2024, 1, 16)}
        )
        self.assertEqual(inspections.count(), 3)

    def test_inspection_list_selector_with_criticality(self):
        """inspection_list avec filtre criticité."""
        inspections = inspection_list({'criticality': 'HIGH'})
        self.assertEqual(inspections.count(), 1)
        self.assertEqual(inspections.first().criticality, 'HIGH')

    def test_inspection_list_selector_with_has_anomaly_true(self):
        """inspection_list avec filtre has_anomaly=true."""
        inspections = inspection_list({'has_anomaly': True})
        self.assertEqual(inspections.count(), 3)
        for insp in inspections:
            self.assertTrue(insp.anomaly)

    def test_inspection_list_selector_with_has_anomaly_false(self):
        """inspection_list avec filtre has_anomaly=false."""
        inspections = inspection_list({'has_anomaly': False})
        self.assertEqual(inspections.count(), 1)
        self.assertEqual(inspections.first().anomaly, '')

    def test_inspection_list_selector_with_search(self):
        """inspection_list avec recherche textuelle."""
        inspections = inspection_list({'search': 'CNC'})
        self.assertEqual(inspections.count(), 2)
        for insp in inspections:
            self.assertEqual(insp.machine.name, 'Tour CNC')

        inspections = inspection_list({'search': 'Fuite'})
        self.assertEqual(inspections.count(), 1)
        self.assertEqual(inspections.first().anomaly, 'Fuite')

        inspections = inspection_list({'search': 'Chariot'})
        self.assertEqual(inspections.count(), 1)
        self.assertEqual(inspections.first().machine.name, 'Chariot')

    def test_inspection_list_selector_combined_filters(self):
        """inspection_list avec filtres combinés."""
        inspections = inspection_list(
            {
                'branch': self.branch1.pk,
                'criticality': 'CRITICAL',
                'has_anomaly': True,
            }
        )
        self.assertEqual(inspections.count(), 1)
        self.assertEqual(inspections.first().anomaly, 'Fuite')
        self.assertEqual(inspections.first().criticality, 'CRITICAL')
        self.assertEqual(inspections.first().machine.branch, self.branch1)

    def test_inspection_get_selector(self):
        """inspection_get retourne l'inspection par PK."""
        inspection = inspection_get(self.inspection1.pk)
        self.assertEqual(inspection, self.inspection1)
        self.assertIsNone(inspection_get(99999))

    def test_inspection_get_with_relations(self):
        """inspection_get précharge les relations."""
        inspection = inspection_get(self.inspection1.pk)
        # Vérifier que les relations sont accessibles sans requêtes supplémentaires
        self.assertEqual(inspection.machine.name, 'Tour CNC')
        self.assertEqual(inspection.machine.branch.name, 'Production')
        self.assertEqual(inspection.created_by.username, 'testuser')

    def test_inspection_stats(self):
        """Test des statistiques d'inspections."""
        stats = inspection_stats()
        self.assertEqual(stats['totals']['total_inspections'], 4)
        self.assertEqual(stats['totals']['total_anomalies'], 3)
        self.assertEqual(stats['totals']['total_intervention_time'], 270)
        self.assertEqual(stats['totals']['avg_intervention_time'], 90.0)

        # Répartition par criticité
        by_criticality = {item['criticality']: item['count'] for item in stats['by_criticality']}
        self.assertEqual(by_criticality.get('HIGH'), 1)
        self.assertEqual(by_criticality.get('CRITICAL'), 1)
        self.assertEqual(by_criticality.get('MEDIUM'), 1)

        # Répartition par branche
        by_branch = {item['machine__branch__name']: item['count'] for item in stats['by_branch']}
        self.assertEqual(by_branch.get('Production'), 3)
        self.assertEqual(by_branch.get('Maintenance'), 1)

        # Top machines par anomalies
        # machine1 (1), machine2 (1), machine3 (1) = 3 machines avec anomalies
        self.assertEqual(len(stats['top_machines']), 3)
        # Toutes ont 1 anomalie, ordonnées par nom
        self.assertEqual(stats['top_machines'][0]['anomaly_count'], 1)

    def test_inspection_stats_with_filters(self):
        """Test des statistiques avec filtres."""
        stats = inspection_stats({'branch': self.branch2.pk})
        self.assertEqual(stats['totals']['total_inspections'], 1)
        self.assertEqual(stats['totals']['total_anomalies'], 1)
        self.assertEqual(stats['totals']['total_intervention_time'], 90)

        stats = inspection_stats({'date_from': date(2024, 2, 1)})
        self.assertEqual(stats['totals']['total_inspections'], 1)
