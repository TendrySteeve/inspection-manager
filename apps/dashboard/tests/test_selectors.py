"""
Tests pour les sélecteurs de l'application dashboard.
"""

from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.branches.models import Branch
from apps.dashboard.selectors import (
    get_anomalies_by_criticality,
    get_dashboard_data,
    get_dashboard_stats,
    get_inspections_by_branch,
    get_inspections_by_month,
    get_intervention_time_stats,
    get_top_machines_by_anomalies,
)
from apps.inspections.models import Inspection
from apps.machines.models import Machine

User = get_user_model()


class DashboardSelectorTests(TestCase):
    """Tests pour les sélecteurs du tableau de bord."""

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

        # Inspections sans anomalie
        Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='',
            criticality='',
            created_by=self.user,
        )
        Inspection.objects.create(
            machine=self.machine2,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            anomaly='',
            criticality='',
            created_by=self.user,
        )

        # Inspections avec anomalies
        Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(9, 0),
            anomaly='Usure anormale',
            criticality='HIGH',
            estimated_intervention_minutes=120,
            created_by=self.user,
        )
        Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(11, 0),
            anomaly='Vibration',
            criticality='MEDIUM',
            estimated_intervention_minutes=90,
            created_by=self.user,
        )
        Inspection.objects.create(
            machine=self.machine2,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 0),
            anomaly='Fuite',
            criticality='CRITICAL',
            estimated_intervention_minutes=60,
            created_by=self.user,
        )
        Inspection.objects.create(
            machine=self.machine3,
            inspection_date=date(2024, 2, 1),
            inspection_time=time(14, 0),
            anomaly='Surchauffe',
            criticality='LOW',
            estimated_intervention_minutes=30,
            created_by=self.user,
        )

    def test_get_dashboard_stats(self):
        """Test des statistiques globales."""
        stats = get_dashboard_stats()
        self.assertEqual(stats['totals']['total_inspections'], 6)
        self.assertEqual(stats['totals']['total_anomalies'], 4)
        self.assertEqual(stats['totals']['total_intervention_time'], 300)
        self.assertEqual(stats['totals']['avg_intervention_time'], 75.0)

    def test_get_dashboard_stats_with_filters(self):
        """Test des statistiques avec filtres."""
        stats = get_dashboard_stats({'branch': self.branch1.pk})
        self.assertEqual(stats['totals']['total_inspections'], 5)
        self.assertEqual(stats['totals']['total_anomalies'], 3)

        stats = get_dashboard_stats({'date_from': date(2024, 2, 1)})
        self.assertEqual(stats['totals']['total_inspections'], 1)
        self.assertEqual(stats['totals']['total_anomalies'], 1)

    def test_get_anomalies_by_criticality(self):
        """Test de la répartition par criticité."""
        data = get_anomalies_by_criticality()
        self.assertEqual(len(data), 4)

        by_crit = {item['criticality']: item for item in data}
        self.assertEqual(by_crit['HIGH']['count'], 1)
        self.assertEqual(by_crit['MEDIUM']['count'], 1)
        self.assertEqual(by_crit['CRITICAL']['count'], 1)
        self.assertEqual(by_crit['LOW']['count'], 1)

        # Vérifier les labels
        self.assertEqual(by_crit['HIGH']['label'], 'Élevée')
        self.assertEqual(by_crit['CRITICAL']['label'], 'Critique')

    def test_get_anomalies_by_criticality_with_filters(self):
        """Test avec filtres."""
        data = get_anomalies_by_criticality({'branch': self.branch1.pk})
        self.assertEqual(len(data), 3)  # Pas de LOW dans branch1

        by_crit = {item['criticality']: item for item in data}
        self.assertEqual(by_crit['HIGH']['count'], 1)
        self.assertEqual(by_crit['MEDIUM']['count'], 1)
        self.assertEqual(by_crit['CRITICAL']['count'], 1)
        self.assertNotIn('LOW', by_crit)

    def test_get_inspections_by_branch(self):
        """Test de la répartition par branche."""
        data = get_inspections_by_branch()
        self.assertEqual(len(data), 2)

        by_branch = {item['branch_name']: item for item in data}
        self.assertEqual(by_branch['Production']['count'], 5)
        self.assertEqual(by_branch['Maintenance']['count'], 1)

    def test_get_inspections_by_branch_with_filters(self):
        """Test avec filtres."""
        data = get_inspections_by_branch({'date_from': date(2024, 2, 1)})
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['branch_name'], 'Maintenance')
        self.assertEqual(data[0]['count'], 1)

    def test_get_top_machines_by_anomalies(self):
        """Test du top machines par anomalies."""
        data = get_top_machines_by_anomalies()
        self.assertEqual(len(data), 3)

        # machine1 a 2 anomalies, machine2 en a 1, machine3 en a 1
        self.assertEqual(data[0]['machine_name'], 'Tour CNC')
        self.assertEqual(data[0]['anomaly_count'], 2)
        self.assertEqual(data[0]['machine_reference'], 'MCH-001')
        self.assertEqual(data[0]['branch_name'], 'Production')

        # Les deux suivantes ont 1 anomalie chacune, ordonnées par nom
        names = [item['machine_name'] for item in data[1:]]
        self.assertIn('Chariot', names)
        self.assertIn('Presse', names)

    def test_get_top_machines_by_anomalies_limit(self):
        """Test de la limite."""
        data = get_top_machines_by_anomalies(limit=2)
        self.assertEqual(len(data), 2)

    def test_get_top_machines_with_filters(self):
        """Test avec filtres."""
        data = get_top_machines_by_anomalies({'branch': self.branch2.pk})
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['machine_name'], 'Chariot')
        self.assertEqual(data[0]['anomaly_count'], 1)

    def test_get_inspections_by_month(self):
        """Test de l'évolution mensuelle."""
        data = get_inspections_by_month()
        self.assertEqual(len(data), 2)  # Janvier et Février 2024

        # Janvier 2024
        jan = next(d for d in data if d['month'] == '2024-01')
        self.assertEqual(jan['total_inspections'], 5)
        self.assertEqual(jan['total_anomalies'], 3)

        # Février 2024
        feb = next(d for d in data if d['month'] == '2024-02')
        self.assertEqual(feb['total_inspections'], 1)
        self.assertEqual(feb['total_anomalies'], 1)

    def test_get_inspections_by_month_with_filters(self):
        """Test avec filtres."""
        data = get_inspections_by_month({'branch': self.branch1.pk})
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['month'], '2024-01')
        self.assertEqual(data[0]['total_inspections'], 5)

    def test_get_intervention_time_stats(self):
        """Test des stats de temps d'intervention."""
        data = get_intervention_time_stats()

        # Global
        self.assertEqual(data['global']['count'], 4)
        self.assertEqual(data['global']['total_time'], 300)
        self.assertEqual(data['global']['avg_time'], 75.0)

        # Par criticité
        by_crit = {item['criticality']: item for item in data['by_criticality']}
        self.assertEqual(len(by_crit), 4)

        self.assertEqual(by_crit['HIGH']['count'], 1)
        self.assertEqual(by_crit['HIGH']['avg_time'], 120)

        self.assertEqual(by_crit['MEDIUM']['count'], 1)
        self.assertEqual(by_crit['MEDIUM']['avg_time'], 90)

        self.assertEqual(by_crit['CRITICAL']['count'], 1)
        self.assertEqual(by_crit['CRITICAL']['avg_time'], 60)

        self.assertEqual(by_crit['LOW']['count'], 1)
        self.assertEqual(by_crit['LOW']['avg_time'], 30)

    def test_get_intervention_time_stats_with_filters(self):
        """Test avec filtres."""
        data = get_intervention_time_stats({'branch': self.branch1.pk})
        self.assertEqual(data['global']['count'], 3)
        self.assertEqual(data['global']['total_time'], 270)
        self.assertEqual(len(data['by_criticality']), 3)  # Pas de LOW

    def test_get_dashboard_data(self):
        """Test de la fonction complète."""
        data = get_dashboard_data()

        self.assertIn('totals', data)
        self.assertIn('anomalies_by_criticality', data)
        self.assertIn('inspections_by_branch', data)
        self.assertIn('top_machines', data)
        self.assertIn('inspections_by_month', data)
        self.assertIn('intervention_time_stats', data)

        self.assertEqual(data['totals']['total_inspections'], 6)
        self.assertEqual(len(data['anomalies_by_criticality']), 4)
        self.assertEqual(len(data['inspections_by_branch']), 2)
        self.assertEqual(len(data['top_machines']), 3)
        self.assertEqual(len(data['inspections_by_month']), 2)
        self.assertEqual(len(data['intervention_time_stats']['by_criticality']), 4)

    def test_get_dashboard_data_with_filters(self):
        """Test de la fonction complète avec filtres."""
        data = get_dashboard_data({'branch': self.branch2.pk})

        self.assertEqual(data['totals']['total_inspections'], 1)
        self.assertEqual(data['totals']['total_anomalies'], 1)
        self.assertEqual(len(data['anomalies_by_criticality']), 1)
        self.assertEqual(data['anomalies_by_criticality'][0]['criticality'], 'LOW')
        self.assertEqual(len(data['top_machines']), 1)
        self.assertEqual(data['top_machines'][0]['machine_name'], 'Chariot')
