"""
Tests pour les services de l'application inspections.
"""

from datetime import date, time

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.branches.models import Branch
from apps.inspections.models import Inspection
from apps.inspections.services import create_inspection, delete_inspection, update_inspection
from apps.machines.models import Machine

User = get_user_model()


class InspectionServiceTests(TestCase):
    """Tests pour les services d'inspections."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.branch = Branch.objects.create(name='Production')
        self.machine = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch
        )

    def test_create_inspection_success(self):
        """Création d'une inspection valide sans anomalie."""
        inspection = create_inspection(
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
        """Création d'une inspection avec anomalie et criticité."""
        inspection = create_inspection(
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

    def test_create_inspection_anomaly_without_criticality_raises(self):
        """Échec si anomalie sans criticité."""
        with self.assertRaises(ValidationError) as cm:
            create_inspection(
                machine=self.machine,
                inspection_date=date(2024, 1, 15),
                inspection_time=time(10, 30),
                anomaly='Fuite',
                criticality='',
                created_by=self.user,
            )
        self.assertIn('criticality', cm.exception.message_dict)
        self.assertEqual(
            cm.exception.message_dict['criticality'][0],
            "La criticité est obligatoire lorsqu'une anomalie est signalée.",
        )

    def test_create_inspection_strips_whitespace(self):
        """Les champs texte sont nettoyés des espaces."""
        inspection = create_inspection(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='  Anomalie  ',
            criticality='  MEDIUM  ',
            comment='  Commentaire  ',
            created_by=self.user,
        )
        self.assertEqual(inspection.anomaly, 'Anomalie')
        self.assertEqual(inspection.criticality, 'MEDIUM')
        self.assertEqual(inspection.comment, 'Commentaire')

    def test_update_inspection_success(self):
        """Modification d'une inspection valide."""
        inspection = create_inspection(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Anomalie initiale',
            criticality='LOW',
            created_by=self.user,
        )

        updated = update_inspection(
            inspection=inspection,
            machine=self.machine,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            anomaly='Anomalie modifiée',
            criticality='HIGH',
            estimated_intervention_minutes=180,
            comment='Modifié',
        )
        self.assertEqual(updated.inspection_date, date(2024, 1, 16))
        self.assertEqual(updated.inspection_time, time(14, 0))
        self.assertEqual(updated.anomaly, 'Anomalie modifiée')
        self.assertEqual(updated.criticality, 'HIGH')
        self.assertEqual(updated.estimated_intervention_minutes, 180)
        self.assertEqual(updated.comment, 'Modifié')

    def test_update_inspection_anomaly_without_criticality_raises(self):
        """Échec si modification avec anomalie sans criticité."""
        inspection = create_inspection(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Anomalie',
            criticality='LOW',
            created_by=self.user,
        )

        with self.assertRaises(ValidationError) as cm:
            update_inspection(
                inspection=inspection,
                machine=self.machine,
                inspection_date=date(2024, 1, 16),
                inspection_time=time(14, 0),
                anomaly='Nouvelle anomalie',
                criticality='',
            )
        self.assertIn('criticality', cm.exception.message_dict)

    def test_update_inspection_remove_anomaly(self):
        """Modification pour retirer l'anomalie (et la criticité)."""
        inspection = create_inspection(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Anomalie',
            criticality='LOW',
            created_by=self.user,
        )

        updated = update_inspection(
            inspection=inspection,
            machine=self.machine,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            anomaly='',
            criticality='',
        )
        self.assertEqual(updated.anomaly, '')
        self.assertEqual(updated.criticality, '')

    def test_update_inspection_strips_whitespace(self):
        """Les champs texte sont nettoyés lors de la modification."""
        inspection = create_inspection(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            created_by=self.user,
        )

        updated = update_inspection(
            inspection=inspection,
            machine=self.machine,
            inspection_date=date(2024, 1, 16),
            inspection_time=time(14, 0),
            anomaly='  Modifiée  ',
            criticality='  CRITICAL  ',
            comment='  Commentaire  ',
        )
        self.assertEqual(updated.anomaly, 'Modifiée')
        self.assertEqual(updated.criticality, 'CRITICAL')
        self.assertEqual(updated.comment, 'Commentaire')

    def test_delete_inspection_success(self):
        """Suppression d'une inspection."""
        inspection = create_inspection(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            created_by=self.user,
        )
        inspection_pk = inspection.pk

        delete_inspection(inspection=inspection)

        self.assertFalse(Inspection.objects.filter(pk=inspection_pk).exists())

    def test_delete_inspection_with_anomaly(self):
        """Suppression d'une inspection avec anomalie."""
        inspection = create_inspection(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Fuite',
            criticality='HIGH',
            created_by=self.user,
        )
        inspection_pk = inspection.pk

        delete_inspection(inspection=inspection)

        self.assertFalse(Inspection.objects.filter(pk=inspection_pk).exists())
