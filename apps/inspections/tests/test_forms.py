"""
Tests pour les formulaires de l'application inspections.
"""

from django.test import TestCase

from apps.branches.models import Branch
from apps.inspections.forms import InspectionCreateForm, InspectionUpdateForm
from apps.machines.models import Machine


class InspectionFormTests(TestCase):
    """Tests du formulaire d'inspection (création et modification)."""

    def setUp(self):
        self.branch_a = Branch.objects.create(name='Assemblage')
        self.branch_b = Branch.objects.create(name='Production')
        self.machine_b_press = Machine.objects.create(
            name='Presse', reference='MCH-003', branch=self.branch_b
        )
        self.machine_b_lathe = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch_b
        )
        self.machine_a_robot = Machine.objects.create(
            name='Bras robot', reference='MCH-002', branch=self.branch_a
        )
        self.valid_data = {
            'machine': self.machine_b_lathe.pk,
            'inspection_date': '2024-01-15',
            'inspection_time': '10:30',
            'anomaly': '',
            'criticality': '',
            'estimated_intervention_minutes': '',
            'comment': '',
        }

    def _choices(self, form_class=InspectionCreateForm):
        form = form_class()
        return list(form.fields['machine'].choices)

    def test_machine_choices_are_grouped_by_branch(self):
        """Les machines sont regroupées par branche, elle-même triée par nom."""
        choices = self._choices()

        self.assertEqual(choices[0], ('', '--- Sélectionner une machine ---'))
        self.assertEqual([label for label, _ in choices[1:]], ['Assemblage', 'Production'])

    def test_machine_choices_are_sorted_inside_a_branch(self):
        """À l'intérieur d'une branche, les machines sont triées par nom."""
        choices = dict(self._choices())
        production_labels = [label for _, label in choices['Production']]

        self.assertEqual(
            production_labels,
            ['Presse (MCH-003)', 'Tour CNC (MCH-001)'],
        )

    def test_machine_widget_renders_optgroups(self):
        """Le rendu HTML contient bien des optgroups par branche."""
        html = str(InspectionCreateForm()['machine'])

        self.assertIn('<optgroup label="Assemblage">', html)
        self.assertIn('<optgroup label="Production">', html)

    def test_update_form_keeps_grouped_choices(self):
        """Le formulaire de modification bénéficie du même regroupement."""
        choices = self._choices(InspectionUpdateForm)
        self.assertEqual(choices[1][0], 'Assemblage')

    def test_form_accepts_no_anomaly_without_criticality(self):
        """Une inspection sans anomalie est valide sans criticité."""
        form = InspectionCreateForm(data=self.valid_data)

        self.assertTrue(form.is_valid(), form.errors)

    def test_form_requires_criticality_when_anomaly(self):
        """Une anomalie sans criticité est refusée."""
        data = {**self.valid_data, 'anomaly': 'Fuite hydraulique'}
        form = InspectionCreateForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('criticality', form.errors)

    def test_form_accepts_anomaly_with_criticality(self):
        """Une anomalie accompagnée d'une criticité est valide."""
        data = {
            **self.valid_data,
            'anomaly': 'Fuite hydraulique',
            'criticality': 'HIGH',
            'estimated_intervention_minutes': '90',
        }
        form = InspectionCreateForm(data=data)

        self.assertTrue(form.is_valid(), form.errors)
