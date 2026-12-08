"""
Tests pour les modèles de l'application inspections.
"""

from datetime import date, time

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.branches.models import Branch
from apps.inspections.models import Inspection
from apps.machines.models import Machine

User = get_user_model()


class InspectionModelTests(TestCase):
    """Tests pour le modèle Inspection."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.branch = Branch.objects.create(name='Production', description='Usine principale')
        self.machine = Machine.objects.create(
            name='Tour CNC',
            reference='MCH-001',
            branch=self.branch,
            description='Tour à commande numérique',
        )

    def test_create_inspection_without_anomaly(self):
        """Création d'une inspection sans anomalie (valide)."""
        inspection = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='',
            criticality='',
            estimated_intervention_minutes=None,
            comment='RAS',
            created_by=self.user,
        )
        self.assertEqual(inspection.machine, self.machine)
        self.assertEqual(inspection.anomaly, '')
        self.assertEqual(inspection.criticality, '')
        self.assertIsNone(inspection.estimated_intervention_minutes)
        self.assertEqual(inspection.comment, 'RAS')
        self.assertEqual(inspection.created_by, self.user)

    def test_create_inspection_with_anomaly_and_criticality(self):
        """Création d'une inspection avec anomalie et criticité (valide)."""
        inspection = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Usure anormale',
            criticality='HIGH',
            estimated_intervention_minutes=120,
            comment='Intervention planifiée',
            created_by=self.user,
        )
        self.assertEqual(inspection.anomaly, 'Usure anormale')
        self.assertEqual(inspection.criticality, 'HIGH')
        self.assertEqual(inspection.estimated_intervention_minutes, 120)

    def test_create_inspection_with_anomaly_no_criticality_raises(self):
        """Échec si anomalie sans criticité."""
        inspection = Inspection(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Fuite huile',
            criticality='',
            created_by=self.user,
        )
        with self.assertRaises(ValidationError) as cm:
            inspection.full_clean()
        self.assertIn('criticality', cm.exception.message_dict)
        self.assertEqual(
            cm.exception.message_dict['criticality'][0],
            "La criticité est obligatoire lorsqu'une anomalie est signalée.",
        )

    def test_criticality_choices(self):
        """Vérifier les choix de criticité."""
        choices = dict(Inspection.Criticality.choices)
        self.assertEqual(choices['LOW'], 'Faible')
        self.assertEqual(choices['MEDIUM'], 'Moyenne')
        self.assertEqual(choices['HIGH'], 'Élevée')
        self.assertEqual(choices['CRITICAL'], 'Critique')

    def test_str_representation(self):
        """Test de la représentation string."""
        inspection_ok = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='',
            criticality='',
            created_by=self.user,
        )
        self.assertIn('OK', str(inspection_ok))

        inspection_anomaly = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            anomaly='Vibration',
            criticality='MEDIUM',
            created_by=self.user,
        )
        self.assertIn('Anomalie', str(inspection_anomaly))

    def test_get_absolute_url(self):
        """Test de l'URL absolue."""
        inspection = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            created_by=self.user,
        )
        expected = f'/inspections/{inspection.pk}/'
        self.assertEqual(inspection.get_absolute_url(), expected)

    def test_get_update_url(self):
        """Test de l'URL de modification."""
        inspection = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            created_by=self.user,
        )
        expected = f'/inspections/{inspection.pk}/edit/'
        self.assertEqual(inspection.get_update_url(), expected)

    def test_get_delete_url(self):
        """Test de l'URL de suppression."""
        inspection = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            created_by=self.user,
        )
        expected = f'/inspections/{inspection.pk}/delete/'
        self.assertEqual(inspection.get_delete_url(), expected)

    def test_ordering(self):
        """Test de l'ordonnancement par défaut."""
        Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            created_by=self.user,
        )
        Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(9, 0),
            created_by=self.user,
        )
        Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            created_by=self.user,
        )

        inspections = list(Inspection.objects.all())
        # Le plus récent d'abord (date, puis heure, puis created_at)
        self.assertEqual(inspections[0].inspection_date, date(2024, 1, 16))
        self.assertEqual(inspections[0].inspection_time, time(14, 0))
        self.assertEqual(inspections[1].inspection_time, time(9, 0))
        self.assertEqual(inspections[2].inspection_date, date(2024, 1, 15))

    def test_on_delete_protect_machine(self):
        """La suppression d'une machine avec inspections doit échouer (PROTECT)."""
        Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            created_by=self.user,
        )
        from django.db.models import ProtectedError

        with self.assertRaises(ProtectedError):
            self.machine.delete()

    def test_on_delete_protect_user(self):
        """La suppression d'un utilisateur avec inspections doit échouer (PROTECT)."""
        Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            created_by=self.user,
        )
        from django.db.models import ProtectedError

        with self.assertRaises(ProtectedError):
            self.user.delete()
