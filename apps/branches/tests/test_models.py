"""
Tests pour le modèle Branch.
"""

from django.db import IntegrityError
from django.test import TestCase

from apps.branches.models import Branch


class BranchModelTests(TestCase):
    """Tests pour le modèle Branch."""

    def test_create_branch(self):
        """Création d'une branche valide."""
        branch = Branch.objects.create(name='Production', description='Usine principale')
        self.assertEqual(branch.name, 'Production')
        self.assertEqual(branch.description, 'Usine principale')
        self.assertIsNotNone(branch.created_at)
        self.assertIsNotNone(branch.updated_at)

    def test_create_branch_without_description(self):
        """Création d'une branche sans description (optionnelle)."""
        branch = Branch.objects.create(name='Maintenance')
        self.assertEqual(branch.description, '')

    def test_branch_name_unique(self):
        """Le nom de branche doit être unique."""
        Branch.objects.create(name='Production')
        with self.assertRaises(IntegrityError):
            Branch.objects.create(name='Production')

    def test_branch_str(self):
        """__str__ retourne le nom."""
        branch = Branch.objects.create(name='Production')
        self.assertEqual(str(branch), 'Production')

    def test_branch_ordering(self):
        """Ordre par nom (Meta.ordering)."""
        Branch.objects.create(name='Zebra')
        Branch.objects.create(name='Alpha')
        Branch.objects.create(name='Beta')
        names = list(Branch.objects.values_list('name', flat=True))
        self.assertEqual(names, ['Alpha', 'Beta', 'Zebra'])

    def test_get_absolute_url(self):
        """get_absolute_url retourne l'URL de détail (testé quand URLs existent)."""
        branch = Branch.objects.create(name='Production')
        # URL non définie pour l'instant (T-021)
        # self.assertEqual(branch.get_absolute_url(), f"/branches/{branch.pk}/")
        self.assertTrue(hasattr(branch, 'get_absolute_url'))

    def test_verbose_names(self):
        """Noms verbose en français."""
        self.assertEqual(Branch._meta.verbose_name, 'Branche')
        self.assertEqual(Branch._meta.verbose_name_plural, 'Branches')
