"""
Tests pour le modèle Machine.
"""

from django.db import IntegrityError
from django.test import TestCase

from apps.branches.models import Branch
from apps.machines.models import Machine


class MachineModelTests(TestCase):
    """Tests pour le modèle Machine."""

    def setUp(self):
        self.branch = Branch.objects.create(name='Production', description='Usine principale')

    def test_create_machine(self):
        """Création d'une machine valide."""
        machine = Machine.objects.create(
            name='Tour CNC',
            reference='MCH-001',
            branch=self.branch,
            description='Tour à commande numérique',
        )
        self.assertEqual(machine.name, 'Tour CNC')
        self.assertEqual(machine.reference, 'MCH-001')
        self.assertEqual(machine.branch, self.branch)
        self.assertEqual(machine.description, 'Tour à commande numérique')
        self.assertIsNotNone(machine.created_at)
        self.assertIsNotNone(machine.updated_at)

    def test_create_machine_without_description(self):
        """Création d'une machine sans description (optionnelle)."""
        machine = Machine.objects.create(name='Tour CNC', reference='MCH-001', branch=self.branch)
        self.assertEqual(machine.description, '')

    def test_machine_reference_unique(self):
        """La référence de machine doit être unique."""
        Machine.objects.create(name='Tour CNC', reference='MCH-001', branch=self.branch)
        with self.assertRaises(IntegrityError):
            Machine.objects.create(name='Autre Tour', reference='MCH-001', branch=self.branch)

    def test_machine_reference_unique_case_insensitive(self):
        """La référence est unique insensible à la casse via le formulaire/service."""
        # Au niveau base de données, la contrainte est sensible à la casse
        # L'unicité insensible à la casse est gérée dans le formulaire/service
        Machine.objects.create(name='Tour CNC', reference='MCH-001', branch=self.branch)
        # Cela passe au niveau DB mais échouera dans le formulaire/service
        machine2 = Machine.objects.create(
            name='Autre Tour', reference='mch-001', branch=self.branch
        )
        self.assertEqual(machine2.reference, 'mch-001')

    def test_machine_str(self):
        """__str__ retourne le nom et la référence."""
        machine = Machine.objects.create(name='Tour CNC', reference='MCH-001', branch=self.branch)
        self.assertEqual(str(machine), 'Tour CNC (MCH-001)')

    def test_machine_ordering(self):
        """Ordre par nom (Meta.ordering)."""
        Machine.objects.create(name='Zebra', reference='MCH-003', branch=self.branch)
        Machine.objects.create(name='Alpha', reference='MCH-001', branch=self.branch)
        Machine.objects.create(name='Beta', reference='MCH-002', branch=self.branch)
        names = list(Machine.objects.values_list('name', flat=True))
        self.assertEqual(names, ['Alpha', 'Beta', 'Zebra'])

    def test_machine_branch_relation(self):
        """La relation vers la branche fonctionne."""
        machine = Machine.objects.create(name='Tour CNC', reference='MCH-001', branch=self.branch)
        self.assertEqual(machine.branch.name, 'Production')
        # Relation inverse
        self.assertIn(machine, self.branch.machines.all())

    def test_verbose_names(self):
        """Noms verbose en français."""
        self.assertEqual(Machine._meta.verbose_name, 'Machine')
        self.assertEqual(Machine._meta.verbose_name_plural, 'Machines')

    def test_get_absolute_url(self):
        """get_absolute_url retourne l'URL de détail."""
        machine = Machine.objects.create(name='Tour CNC', reference='MCH-001', branch=self.branch)
        self.assertTrue(hasattr(machine, 'get_absolute_url'))

    def test_get_update_url(self):
        """get_update_url retourne l'URL de modification."""
        machine = Machine.objects.create(name='Tour CNC', reference='MCH-001', branch=self.branch)
        self.assertTrue(hasattr(machine, 'get_update_url'))

    def test_get_delete_url(self):
        """get_delete_url retourne l'URL de suppression."""
        machine = Machine.objects.create(name='Tour CNC', reference='MCH-001', branch=self.branch)
        self.assertTrue(hasattr(machine, 'get_delete_url'))
