"""
Tests pour les vues de l'application branches.
"""

from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from apps.accounts.tests.test_auth import User
from apps.branches.models import Branch
from apps.branches.services import create_branch, delete_branch, update_branch


class BranchListViewTests(TestCase):
    """Tests pour la vue de liste des branches."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.list_url = reverse('branches:branch_list')

        # Créer quelques branches pour les tests
        self.branch1 = Branch.objects.create(name='Production', description='Usine principale')
        self.branch2 = Branch.objects.create(name='Maintenance', description='Atelier maintenance')
        self.branch3 = Branch.objects.create(name='Logistique')

    def test_branch_list_accessible(self):
        """La liste des branches est accessible pour un utilisateur connecté."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'branches/branch_list.html')

    def test_branch_list_contains_branches(self):
        """La liste affiche les branches créées."""
        response = self.client.get(self.list_url)
        self.assertContains(response, 'Production')
        self.assertContains(response, 'Maintenance')
        self.assertContains(response, 'Logistique')

    def test_branch_list_ordering(self):
        """Les branches sont ordonnées par nom."""
        response = self.client.get(self.list_url)
        content = response.content.decode()
        # Vérifier l'ordre alphabétique
        self.assertLess(content.index('Logistique'), content.index('Maintenance'))
        self.assertLess(content.index('Maintenance'), content.index('Production'))

    def test_branch_list_hides_delete_for_regular_user(self):
        """Le lien de suppression n'est pas affiché aux utilisateurs standard."""
        response = self.client.get(self.list_url)
        delete_url = reverse('branches:branch_delete', kwargs={'pk': self.branch1.pk})
        self.assertNotContains(response, delete_url)

    def test_branch_list_pagination(self):
        """La pagination fonctionne."""
        # Créer plus de 20 branches (paginate_by = 20)
        for i in range(25):
            Branch.objects.create(name=f'Branche {i:02d}')
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        # Vérifier que la pagination est présente
        self.assertContains(response, 'Page 1 sur 2')

    def test_branch_list_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.list_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.list_url}')


class BranchDetailViewTests(TestCase):
    """Tests pour la vue de détail d'une branche."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.branch = Branch.objects.create(name='Production', description='Usine principale')
        self.detail_url = reverse('branches:branch_detail', kwargs={'pk': self.branch.pk})

    def test_branch_detail_accessible(self):
        """Le détail d'une branche est accessible."""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'branches/branch_detail.html')

    def test_branch_detail_contains_info(self):
        """Le détail affiche les informations de la branche."""
        response = self.client.get(self.detail_url)
        self.assertContains(response, 'Production')
        self.assertContains(response, 'Usine principale')
        self.assertContains(response, 'Créée le')
        self.assertContains(response, 'Modifiée le')

    def test_branch_detail_shows_machines_and_create_link(self):
        """Le détail affiche le nombre de machines et permet d'en créer une."""
        self.branch.machines.create(name='Tour CNC', reference='MCH-001')

        response = self.client.get(self.detail_url)

        self.assertContains(response, '1 machine(s)')
        self.assertContains(response, 'Tour CNC')
        self.assertContains(
            response,
            f'{reverse("machines:machine_create")}?branch={self.branch.pk}',
        )

    def test_branch_detail_404(self):
        """Une branche inexistante retourne 404."""
        url = reverse('branches:branch_detail', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_branch_detail_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.detail_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.detail_url}')


class BranchCreateViewTests(TestCase):
    """Tests pour la vue de création d'une branche."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.create_url = reverse('branches:branch_create')

    def test_branch_create_get(self):
        """Le formulaire de création est accessible."""
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'branches/branch_form.html')

    def test_branch_create_success(self):
        """Création d'une branche valide."""
        response = self.client.post(
            self.create_url,
            {'name': 'Nouvelle Branche', 'description': 'Description de test'},
        )
        self.assertRedirects(response, reverse('branches:branch_list'))
        self.assertTrue(Branch.objects.filter(name='Nouvelle Branche').exists())
        branch = Branch.objects.get(name='Nouvelle Branche')
        self.assertEqual(branch.description, 'Description de test')

    def test_branch_create_without_description(self):
        """Création d'une branche sans description."""
        response = self.client.post(self.create_url, {'name': 'Branche Sans Desc'})
        self.assertRedirects(response, reverse('branches:branch_list'))
        branch = Branch.objects.get(name='Branche Sans Desc')
        self.assertEqual(branch.description, '')

    def test_branch_create_duplicate_name(self):
        """Échec de création si le nom existe déjà (insensible à la casse)."""
        Branch.objects.create(name='Production')
        response = self.client.post(self.create_url, {'name': 'PRODUCTION'})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'], 'name', 'Une branche avec ce nom existe déjà.'
        )

    def test_branch_create_empty_name(self):
        """Échec de création si le nom est vide."""
        response = self.client.post(self.create_url, {'name': '', 'description': 'Test'})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'name', 'Ce champ est obligatoire.')

    def test_branch_create_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.create_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.create_url}')


class BranchUpdateViewTests(TestCase):
    """Tests pour la vue de modification d'une branche."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.branch = Branch.objects.create(name='Production', description='Usine principale')
        self.update_url = reverse('branches:branch_update', kwargs={'pk': self.branch.pk})

    def test_branch_update_get(self):
        """Le formulaire de modification est accessible."""
        response = self.client.get(self.update_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'branches/branch_form.html')

    def test_branch_update_success(self):
        """Modification d'une branche valide."""
        response = self.client.post(
            self.update_url,
            {'name': 'Production Modifiée', 'description': 'Nouvelle description'},
        )
        self.assertRedirects(
            response, reverse('branches:branch_detail', kwargs={'pk': self.branch.pk})
        )
        self.branch.refresh_from_db()
        self.assertEqual(self.branch.name, 'Production Modifiée')
        self.assertEqual(self.branch.description, 'Nouvelle description')

    def test_branch_update_duplicate_name(self):
        """Échec de modification si le nouveau nom existe déjà."""
        Branch.objects.create(name='Autre Branche')
        response = self.client.post(self.update_url, {'name': 'Autre Branche'})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'], 'name', 'Une branche avec ce nom existe déjà.'
        )

    def test_branch_update_same_name(self):
        """Modification avec le même nom (insensible à la casse) doit passer."""
        response = self.client.post(
            self.update_url, {'name': 'PRODUCTION', 'description': 'Modifiée'}
        )
        self.assertRedirects(
            response, reverse('branches:branch_detail', kwargs={'pk': self.branch.pk})
        )
        self.branch.refresh_from_db()
        self.assertEqual(self.branch.name, 'PRODUCTION')

    def test_branch_update_404(self):
        """Modification d'une branche inexistante retourne 404."""
        url = reverse('branches:branch_update', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_branch_update_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.update_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.update_url}')


class BranchDeleteViewTests(TestCase):
    """Tests pour la vue de suppression d'une branche."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.superuser = User.objects.create_superuser(username='admin', password='testpass123')
        self.branch = Branch.objects.create(name='A Supprimer')
        self.delete_url = reverse('branches:branch_delete', kwargs={'pk': self.branch.pk})

    def test_branch_delete_get_superuser(self):
        """La confirmation de suppression est accessible à un administrateur."""
        self.client.force_login(self.superuser)
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'branches/branch_confirm_delete.html')
        self.assertContains(response, 'A Supprimer')

    def test_branch_delete_success_superuser(self):
        """Un administrateur peut supprimer une branche."""
        self.client.force_login(self.superuser)
        branch_pk = self.branch.pk
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, reverse('branches:branch_list'))
        self.assertFalse(Branch.objects.filter(pk=branch_pk).exists())

    def test_branch_delete_regular_user_forbidden(self):
        """Un utilisateur standard ne peut pas supprimer une branche."""
        self.client.force_login(self.user)
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 403)

    def test_branch_delete_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        response = self.client.get(self.delete_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.delete_url}')


class BranchSelectorTests(TestCase):
    """Tests pour les sélecteurs de branches."""

    def setUp(self):
        self.branch1 = Branch.objects.create(name='Production', description='Usine principale')
        self.branch2 = Branch.objects.create(name='Maintenance')
        self.branch3 = Branch.objects.create(name='Logistique', description='Entrepôt')

    def test_branch_list_selector(self):
        """branch_list retourne toutes les branches ordonnées."""
        from apps.branches.selectors import branch_list

        branches = branch_list()
        self.assertEqual(branches.count(), 3)
        names = list(branches.values_list('name', flat=True))
        self.assertEqual(names, ['Logistique', 'Maintenance', 'Production'])

    def test_branch_get_selector(self):
        """branch_get retourne la branche par PK."""
        from apps.branches.selectors import branch_get

        branch = branch_get(self.branch1.pk)
        self.assertEqual(branch, self.branch1)
        self.assertIsNone(branch_get(99999))

    def test_branch_exists_selector(self):
        """branch_exists vérifie l'existence d'un nom."""
        from apps.branches.selectors import branch_exists

        self.assertTrue(branch_exists('Production'))
        self.assertFalse(branch_exists('Inexistante'))
        # Test avec exclusion
        self.assertFalse(branch_exists('Production', exclude_pk=self.branch1.pk))
        self.assertTrue(branch_exists('Production', exclude_pk=self.branch2.pk))


class BranchServiceTests(TestCase):
    """Tests pour les services de branches."""

    def test_create_branch_success(self):
        """Création d'une branche via le service."""
        branch = create_branch(name='Nouvelle Branche', description='Description de test')
        self.assertEqual(branch.name, 'Nouvelle Branche')
        self.assertEqual(branch.description, 'Description de test')
        self.assertIsNotNone(branch.pk)

    def test_create_branch_without_description(self):
        """Création d'une branche sans description."""
        branch = create_branch(name='Branche Sans Desc')
        self.assertEqual(branch.description, '')

    def test_create_branch_duplicate_name_raises(self):
        """Échec si le nom existe déjà (insensible à la casse)."""
        create_branch(name='Production')
        with self.assertRaises(ValidationError):
            create_branch(name='PRODUCTION')

    def test_update_branch_success(self):
        """Modification d'une branche via le service."""
        branch = create_branch(name='Production', description='Originale')
        updated = update_branch(branch=branch, name='Production Modifiée', description='Modifiée')
        self.assertEqual(updated.name, 'Production Modifiée')
        self.assertEqual(updated.description, 'Modifiée')
        branch.refresh_from_db()
        self.assertEqual(branch.name, 'Production Modifiée')

    def test_update_branch_duplicate_name_raises(self):
        """Échec si le nouveau nom existe déjà."""
        create_branch(name='Autre Branche')
        branch = create_branch(name='Production')
        with self.assertRaises(ValidationError):
            update_branch(branch=branch, name='Autre Branche')

    def test_update_branch_same_name_case_insensitive(self):
        """Modification avec le même nom (insensible à la casse) doit passer."""
        branch = create_branch(name='Production')
        updated = update_branch(branch=branch, name='PRODUCTION', description='Modifiée')
        self.assertEqual(updated.name, 'PRODUCTION')

    def test_delete_branch_success(self):
        """Suppression d'une branche via le service."""
        branch = create_branch(name='A Supprimer')
        branch_pk = branch.pk
        delete_branch(branch=branch)
        self.assertFalse(Branch.objects.filter(pk=branch_pk).exists())
