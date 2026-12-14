"""
Tests pour les vues de l'application dashboard.
"""

from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.branches.models import Branch
from apps.inspections.models import Inspection
from apps.machines.models import Machine

User = get_user_model()


class DashboardIndexViewTests(TestCase):
    """Tests pour la vue du tableau de bord."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.dashboard_url = reverse('dashboard:dashboard_index')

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

    def test_dashboard_accessible(self):
        """Le tableau de bord est accessible pour un utilisateur connecté."""
        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard/dashboard_index.html')

    def test_dashboard_shows_active_filter_chip(self):
        """Un filtre actif du tableau de bord devient une pastille retirable."""
        response = self.client.get(self.dashboard_url, {'branch': self.branch1.pk})
        self.assertContains(response, 'filter-chip')
        self.assertContains(response, 'aria-label="Retirer le filtre Branche : Production"')

    def test_dashboard_has_filter_panel(self):
        """Les filtres du tableau de bord sont repliables."""
        response = self.client.get(self.dashboard_url)
        self.assertContains(response, 'filter-panel')

    def test_dashboard_contains_kpis(self):
        """Le tableau de bord affiche les KPIs principaux."""
        response = self.client.get(self.dashboard_url)
        self.assertContains(response, 'Total inspections')
        self.assertContains(response, 'Total anomalies')
        self.assertContains(response, 'Temps moyen intervention')
        self.assertContains(response, 'Temps total estimé')

        # Vérifier les valeurs
        self.assertContains(response, '6')  # total inspections
        self.assertContains(response, '4')  # total anomalies

    def test_dashboard_contains_charts(self):
        """Le tableau de bord contient les canvas pour les graphiques."""
        response = self.client.get(self.dashboard_url)
        self.assertContains(response, 'chartCriticality')
        self.assertContains(response, 'chartBranch')
        self.assertContains(response, 'chartTopMachines')
        self.assertContains(response, 'chartMonthly')
        self.assertContains(response, 'chartInterventionTime')

    def test_dashboard_contains_json_data(self):
        """Les données JSON sont présentes dans la page."""
        response = self.client.get(self.dashboard_url)
        self.assertContains(response, 'chart-criticality-data')
        self.assertContains(response, 'chart-branch-data')
        self.assertContains(response, 'chart-top-machines-data')
        self.assertContains(response, 'chart-monthly-data')
        self.assertContains(response, 'chart-intervention-data')

    def test_dashboard_filter_by_branch(self):
        """Filtrage par branche."""
        response = self.client.get(self.dashboard_url, {'branch': self.branch1.pk})
        self.assertEqual(response.status_code, 200)
        # Vérifier que les données sont filtrées
        self.assertContains(response, '5')  # 5 inspections dans Production

    def test_dashboard_filter_by_date_from(self):
        """Filtrage par date de début."""
        response = self.client.get(self.dashboard_url, {'date_from': '2024-02-01'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '1')  # 1 inspection en février

    def test_dashboard_filter_by_date_to(self):
        """Filtrage par date de fin."""
        response = self.client.get(self.dashboard_url, {'date_to': '2024-01-15'})
        self.assertEqual(response.status_code, 200)
        # 3 inspections le 15 janvier (2 sans anomalie + 1 avec)
        self.assertContains(response, '3')

    def test_dashboard_filter_combined(self):
        """Filtres combinés."""
        response = self.client.get(
            self.dashboard_url,
            {
                'branch': self.branch1.pk,
                'date_from': '2024-01-16',
            },
        )
        self.assertEqual(response.status_code, 200)

    def test_dashboard_contains_filter_form(self):
        """Le formulaire de filtres est présent."""
        response = self.client.get(self.dashboard_url)
        self.assertContains(response, 'name="branch"')
        self.assertContains(response, 'name="machine"')
        self.assertContains(response, 'name="date_from"')
        self.assertContains(response, 'name="date_to"')
        self.assertContains(response, 'Production')
        self.assertContains(response, 'Maintenance')
        self.assertContains(response, 'Tour CNC')

    def test_dashboard_top_machines_table(self):
        """Le tableau des top machines est affiché."""
        response = self.client.get(self.dashboard_url)
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, 'MCH-001')
        self.assertContains(response, '2')  # 2 anomalies

    def test_dashboard_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.dashboard_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.dashboard_url}')

    def test_dashboard_chartjs_loaded(self):
        """Chart.js est chargé localement."""
        response = self.client.get(self.dashboard_url)
        self.assertContains(response, 'chart.min.js')

    def test_dashboard_empty_state(self):
        """Test avec aucune donnée."""
        # Supprimer toutes les inspections
        Inspection.objects.all().delete()

        response = self.client.get(self.dashboard_url)
        self.assertEqual(response.status_code, 200)
        # Les KPIs devraient être à 0
        self.assertContains(response, '0')
