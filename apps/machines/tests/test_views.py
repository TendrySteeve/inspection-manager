"""
Tests pour les vues, selectors et services de l'application machines.
"""

from datetime import date, time

from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from apps.accounts.tests.test_auth import User
from apps.branches.models import Branch
from apps.machines.models import Machine
from apps.machines.selectors import machine_exists, machine_get, machine_list
from apps.machines.services import create_machine, delete_machine, update_machine


class MachineListViewTests(TestCase):
    """Tests pour la vue de liste des machines."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.list_url = reverse('machines:machine_list')

        self.branch1 = Branch.objects.create(name='Production', description='Usine principale')
        self.branch2 = Branch.objects.create(name='Maintenance')

        self.machine1 = Machine.objects.create(
            name='Tour CNC',
            reference='MCH-001',
            branch=self.branch1,
            description='Tour à commande numérique',
        )
        self.machine2 = Machine.objects.create(
            name='Presse hydraulique', reference='MCH-002', branch=self.branch1
        )
        self.machine3 = Machine.objects.create(
            name='Chariot élévateur',
            reference='MCH-003',
            branch=self.branch2,
            description='Chariot 3T',
        )

    def test_machine_list_accessible(self):
        """La liste des machines est accessible pour un utilisateur connecté."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'machines/machine_list.html')

    def test_machine_list_contains_machines(self):
        """La liste affiche les machines créées."""
        response = self.client.get(self.list_url)
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, 'Presse hydraulique')
        self.assertContains(response, 'Chariot élévateur')

    def test_machine_list_ordering(self):
        """Les machines sont ordonnées par nom."""
        response = self.client.get(self.list_url)
        content = response.content.decode()
        self.assertLess(content.index('Chariot élévateur'), content.index('Presse hydraulique'))
        self.assertLess(content.index('Presse hydraulique'), content.index('Tour CNC'))

    def test_machine_list_sort_by_reference(self):
        """Le tri par référence est pris en compte."""
        response = self.client.get(self.list_url, {'ordering': 'reference'})
        content = response.content.decode()
        self.assertLess(content.index('MCH-001'), content.index('MCH-002'))
        self.assertLess(content.index('MCH-002'), content.index('MCH-003'))

    def test_machine_list_invalid_ordering_is_ignored(self):
        """Un tri hors liste blanche est ignoré sans erreur."""
        response = self.client.get(self.list_url, {'ordering': 'branch__password'})
        self.assertEqual(response.status_code, 200)

    def test_machine_list_shows_active_filter_chip(self):
        """Un filtre actif est affiché sous forme de pastille retirable."""
        response = self.client.get(self.list_url, {'branch': self.branch1.pk})
        self.assertContains(response, 'filter-chip')
        self.assertContains(response, 'aria-label="Retirer le filtre Branche : Production"')

    def test_machine_list_has_filter_panel_and_mobile_list(self):
        """Le panneau de filtres et la vue mobile en cartes sont présents."""
        response = self.client.get(self.list_url)
        self.assertContains(response, 'filter-panel')
        self.assertContains(response, 'mobile-list')
        self.assertContains(response, 'sort-link')

    def test_machine_list_hides_delete_for_regular_user(self):
        """Le lien de suppression n'est pas affiché aux utilisateurs standard."""
        response = self.client.get(self.list_url)
        delete_url = reverse('machines:machine_delete', kwargs={'pk': self.machine1.pk})
        self.assertNotContains(response, delete_url)

    def test_machine_list_filter_by_branch(self):
        """Filtre par branche."""
        response = self.client.get(self.list_url, {'branch': self.branch1.pk})
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, 'Presse hydraulique')
        self.assertNotContains(response, 'Chariot élévateur')

    def test_machine_list_search(self):
        """Recherche par nom ou référence."""
        response = self.client.get(self.list_url, {'search': 'CNC'})
        self.assertContains(response, 'Tour CNC')
        self.assertNotContains(response, 'Presse hydraulique')

        response = self.client.get(self.list_url, {'search': 'MCH-002'})
        self.assertContains(response, 'Presse hydraulique')
        self.assertNotContains(response, 'Tour CNC')

    def test_machine_list_pagination(self):
        """La pagination fonctionne."""
        for i in range(25):
            Machine.objects.create(
                name=f'Machine {i:02d}', reference=f'MCH-{i + 10:03d}', branch=self.branch1
            )
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Page 1 sur 2')

    def test_machine_list_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.list_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.list_url}')


class MachineDetailViewTests(TestCase):
    """Tests pour la vue de détail d'une machine."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.branch = Branch.objects.create(name='Production')
        self.machine = Machine.objects.create(
            name='Tour CNC',
            reference='MCH-001',
            branch=self.branch,
            description='Tour à commande numérique',
        )
        self.detail_url = reverse('machines:machine_detail', kwargs={'pk': self.machine.pk})

    def test_machine_detail_accessible(self):
        """Le détail d'une machine est accessible."""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'machines/machine_detail.html')

    def test_machine_detail_contains_info(self):
        """Le détail affiche les informations de la machine."""
        response = self.client.get(self.detail_url)
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, 'MCH-001')
        self.assertContains(response, 'Production')
        self.assertContains(response, 'Tour à commande numérique')
        self.assertContains(response, 'Créée le')
        self.assertContains(response, 'Modifiée le')

    def test_machine_detail_404(self):
        """Une machine inexistante retourne 404."""
        url = reverse('machines:machine_detail', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_machine_detail_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.detail_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.detail_url}')


class MachineDetailInspectionSummaryTests(TestCase):
    """Tests du résumé des inspections sur la fiche machine."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.branch = Branch.objects.create(name='Production')
        self.machine = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch
        )
        self.detail_url = reverse('machines:machine_detail', kwargs={'pk': self.machine.pk})
        self.machine.inspections.create(
            inspection_date=date(2024, 1, 10),
            inspection_time=time(9, 0),
            anomaly='',
            created_by=self.user,
        )
        self.machine.inspections.create(
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Usure anormale',
            criticality='HIGH',
            created_by=self.user,
        )

    def test_machine_detail_shows_inspection_counts(self):
        """La fiche machine affiche le nombre d'inspections et d'anomalies."""
        response = self.client.get(self.detail_url)

        self.assertEqual(response.context['inspection_count'], 2)
        self.assertEqual(response.context['anomaly_count'], 1)
        self.assertEqual(len(response.context['recent_inspections']), 2)
        self.assertContains(response, 'Anomalies signalées')
        self.assertContains(response, 'Dernière inspection')
        self.assertContains(response, 'Usure anormale')

    def test_machine_detail_last_inspection_is_the_most_recent(self):
        """La dernière inspection correspond à la plus récente."""
        response = self.client.get(self.detail_url)

        last_inspection = response.context['last_inspection']
        self.assertEqual(last_inspection.inspection_date, date(2024, 1, 15))

    def test_machine_detail_limits_recent_inspections_to_five(self):
        """Le résumé se limite aux cinq inspections les plus récentes."""
        for day in range(1, 6):
            self.machine.inspections.create(
                inspection_date=date(2024, 2, day),
                inspection_time=time(8, 0),
                anomaly='',
                created_by=self.user,
            )

        response = self.client.get(self.detail_url)

        self.assertEqual(response.context['inspection_count'], 7)
        self.assertEqual(len(response.context['recent_inspections']), 5)

    def test_machine_detail_links_preselect_machine(self):
        """Les liens vers l'historique et la création présélectionnent la machine."""
        response = self.client.get(self.detail_url)

        self.assertContains(
            response,
            f'{reverse("inspections:inspection_list")}?machine={self.machine.pk}',
        )
        self.assertContains(
            response,
            f'{reverse("inspections:inspection_create")}?machine={self.machine.pk}',
        )

    def test_machine_detail_empty_state_links_to_create(self):
        """Sans inspection, la fiche propose d'en créer une pour cette machine."""
        empty_machine = Machine.objects.create(
            name='Presse', reference='MCH-002', branch=self.branch
        )
        response = self.client.get(
            reverse('machines:machine_detail', kwargs={'pk': empty_machine.pk})
        )

        self.assertContains(response, 'Aucune inspection pour cette machine')
        self.assertContains(response, 'Créer la première inspection')


class MachineCreateViewTests(TestCase):
    """Tests pour la vue de création d'une machine."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.create_url = reverse('machines:machine_create')
        self.branch = Branch.objects.create(name='Production')

    def test_machine_create_get(self):
        """Le formulaire de création est accessible."""
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'machines/machine_form.html')

    def test_machine_create_preselects_branch_from_query(self):
        """La branche passée dans l'URL est présélectionnée."""
        response = self.client.get(self.create_url, {'branch': self.branch.pk})
        self.assertContains(response, f'<option value="{self.branch.pk}" selected>')

    def test_machine_create_success(self):
        """Création d'une machine valide."""
        response = self.client.post(
            self.create_url,
            {
                'name': 'Nouvelle Machine',
                'reference': 'MCH-010',
                'branch': self.branch.pk,
                'description': 'Description de test',
            },
        )
        self.assertRedirects(response, reverse('machines:machine_list'))
        self.assertTrue(Machine.objects.filter(reference='MCH-010').exists())
        machine = Machine.objects.get(reference='MCH-010')
        self.assertEqual(machine.name, 'Nouvelle Machine')

    def test_machine_create_without_description(self):
        """Création d'une machine sans description."""
        response = self.client.post(
            self.create_url,
            {'name': 'Machine Sans Desc', 'reference': 'MCH-011', 'branch': self.branch.pk},
        )
        self.assertRedirects(response, reverse('machines:machine_list'))
        machine = Machine.objects.get(reference='MCH-011')
        self.assertEqual(machine.description, '')

    def test_machine_create_duplicate_reference(self):
        """Échec de création si la référence existe déjà (insensible à la casse)."""
        Machine.objects.create(name='Existante', reference='MCH-001', branch=self.branch)
        response = self.client.post(
            self.create_url, {'name': 'Nouvelle', 'reference': 'mch-001', 'branch': self.branch.pk}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'], 'reference', 'Une machine avec cette référence existe déjà.'
        )

    def test_machine_create_empty_required_fields(self):
        """Échec de création si champs obligatoires vides."""
        response = self.client.post(self.create_url, {'name': '', 'reference': '', 'branch': ''})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'name', 'Ce champ est obligatoire.')
        self.assertFormError(response.context['form'], 'reference', 'Ce champ est obligatoire.')
        self.assertFormError(response.context['form'], 'branch', 'Ce champ est obligatoire.')

    def test_machine_create_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.create_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.create_url}')


class MachineUpdateViewTests(TestCase):
    """Tests pour la vue de modification d'une machine."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.branch1 = Branch.objects.create(name='Production')
        self.branch2 = Branch.objects.create(name='Maintenance')
        self.machine = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch1, description='Originale'
        )
        self.update_url = reverse('machines:machine_update', kwargs={'pk': self.machine.pk})

    def test_machine_update_get(self):
        """Le formulaire de modification est accessible."""
        response = self.client.get(self.update_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'machines/machine_form.html')

    def test_machine_update_success(self):
        """Modification d'une machine valide."""
        response = self.client.post(
            self.update_url,
            {
                'name': 'Tour CNC Modifiée',
                'reference': 'MCH-001-MOD',
                'branch': self.branch2.pk,
                'description': 'Modifiée',
            },
        )
        self.assertRedirects(
            response, reverse('machines:machine_detail', kwargs={'pk': self.machine.pk})
        )
        self.machine.refresh_from_db()
        self.assertEqual(self.machine.name, 'Tour CNC Modifiée')
        self.assertEqual(self.machine.reference, 'MCH-001-MOD')
        self.assertEqual(self.machine.branch, self.branch2)
        self.assertEqual(self.machine.description, 'Modifiée')

    def test_machine_update_duplicate_reference(self):
        """Échec de modification si la nouvelle référence existe déjà."""
        Machine.objects.create(name='Autre', reference='MCH-002', branch=self.branch1)
        response = self.client.post(
            self.update_url, {'name': 'Tour', 'reference': 'MCH-002', 'branch': self.branch1.pk}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'], 'reference', 'Une machine avec cette référence existe déjà.'
        )

    def test_machine_update_same_reference_case_insensitive(self):
        """Modification avec la même référence (insensible à la casse) doit passer."""
        response = self.client.post(
            self.update_url,
            {
                'name': 'Tour',
                'reference': 'mch-001',
                'branch': self.branch1.pk,
                'description': 'Modifiée',
            },
        )
        self.assertRedirects(
            response, reverse('machines:machine_detail', kwargs={'pk': self.machine.pk})
        )
        self.machine.refresh_from_db()
        self.assertEqual(self.machine.reference, 'MCH-001')

    def test_machine_update_404(self):
        """Modification d'une machine inexistante retourne 404."""
        url = reverse('machines:machine_update', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_machine_update_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.update_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.update_url}')


class MachineDeleteViewTests(TestCase):
    """Tests pour la vue de suppression d'une machine."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.superuser = User.objects.create_superuser(username='admin', password='testpass123')
        self.branch = Branch.objects.create(name='Production')
        self.machine = Machine.objects.create(
            name='A Supprimer', reference='MCH-999', branch=self.branch
        )
        self.delete_url = reverse('machines:machine_delete', kwargs={'pk': self.machine.pk})

    def test_machine_delete_get_superuser(self):
        """La confirmation de suppression est accessible à un administrateur."""
        self.client.force_login(self.superuser)
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'machines/machine_confirm_delete.html')
        self.assertContains(response, 'A Supprimer')

    def test_machine_delete_success_superuser(self):
        """Un administrateur peut supprimer une machine."""
        self.client.force_login(self.superuser)
        machine_pk = self.machine.pk
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, reverse('machines:machine_list'))
        self.assertFalse(Machine.objects.filter(pk=machine_pk).exists())

    def test_machine_delete_regular_user_forbidden(self):
        """Un utilisateur standard ne peut pas supprimer une machine."""
        self.client.force_login(self.user)
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 403)

    def test_machine_delete_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        response = self.client.get(self.delete_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.delete_url}')


class MachineSelectorTests(TestCase):
    """Tests pour les sélecteurs de machines."""

    def setUp(self):
        self.branch1 = Branch.objects.create(name='Production')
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

    def test_machine_list_selector(self):
        """machine_list retourne toutes les machines ordonnées."""
        machines = machine_list()
        self.assertEqual(machines.count(), 3)
        names = list(machines.values_list('name', flat=True))
        self.assertEqual(names, ['Chariot', 'Presse', 'Tour CNC'])

    def test_machine_list_selector_with_branch_filter(self):
        """machine_list avec filtre branche."""
        machines = machine_list({'branch': self.branch1.pk})
        self.assertEqual(machines.count(), 2)
        names = list(machines.values_list('name', flat=True))
        self.assertEqual(names, ['Presse', 'Tour CNC'])

    def test_machine_list_selector_with_search(self):
        """machine_list avec recherche."""
        machines = machine_list({'search': 'CNC'})
        self.assertEqual(machines.count(), 1)
        self.assertEqual(machines.first().name, 'Tour CNC')

    def test_machine_get_selector(self):
        """machine_get retourne la machine par PK."""
        machine = machine_get(self.machine1.pk)
        self.assertEqual(machine, self.machine1)
        self.assertIsNone(machine_get(99999))

    def test_machine_exists_selector(self):
        """machine_exists vérifie l'existence d'une référence."""
        self.assertTrue(machine_exists('MCH-001'))
        self.assertFalse(machine_exists('MCH-999'))
        # Test avec exclusion
        self.assertFalse(machine_exists('MCH-001', exclude_pk=self.machine1.pk))
        self.assertTrue(machine_exists('MCH-001', exclude_pk=self.machine2.pk))


class MachineServiceTests(TestCase):
    """Tests pour les services de machines."""

    def setUp(self):
        self.branch1 = Branch.objects.create(name='Production')
        self.branch2 = Branch.objects.create(name='Maintenance')

    def test_create_machine_success(self):
        """Création d'une machine via le service."""
        machine = create_machine(
            name='Nouvelle Machine',
            reference='MCH-010',
            branch=self.branch1,
            description='Description de test',
        )
        self.assertEqual(machine.name, 'Nouvelle Machine')
        self.assertEqual(machine.reference, 'MCH-010')
        self.assertEqual(machine.branch, self.branch1)
        self.assertEqual(machine.description, 'Description de test')

    def test_create_machine_without_description(self):
        """Création d'une machine sans description."""
        machine = create_machine(name='Machine Sans Desc', reference='MCH-011', branch=self.branch1)
        self.assertEqual(machine.description, '')

    def test_create_machine_duplicate_reference_raises(self):
        """Échec si la référence existe déjà (insensible à la casse)."""
        create_machine(name='Existante', reference='MCH-001', branch=self.branch1)
        with self.assertRaises(ValidationError):
            create_machine(name='Nouvelle', reference='mch-001', branch=self.branch1)

    def test_update_machine_success(self):
        """Modification d'une machine via le service."""
        machine = create_machine(
            name='Tour CNC', reference='MCH-001', branch=self.branch1, description='Originale'
        )
        updated = update_machine(
            machine=machine,
            name='Tour Modifiée',
            reference='MCH-001-MOD',
            branch=self.branch2,
            description='Modifiée',
        )
        self.assertEqual(updated.name, 'Tour Modifiée')
        self.assertEqual(updated.reference, 'MCH-001-MOD')
        self.assertEqual(updated.branch, self.branch2)
        self.assertEqual(updated.description, 'Modifiée')
        machine.refresh_from_db()
        self.assertEqual(machine.name, 'Tour Modifiée')

    def test_update_machine_duplicate_reference_raises(self):
        """Échec si la nouvelle référence existe déjà."""
        create_machine(name='Autre', reference='MCH-002', branch=self.branch1)
        machine = create_machine(name='Tour', reference='MCH-001', branch=self.branch1)
        with self.assertRaises(ValidationError):
            update_machine(machine=machine, name='Tour', reference='MCH-002', branch=self.branch1)

    def test_update_machine_same_reference_case_insensitive(self):
        """Modification avec la même référence (insensible à la casse) doit passer."""
        machine = create_machine(name='Tour', reference='MCH-001', branch=self.branch1)
        updated = update_machine(
            machine=machine,
            name='Tour',
            reference='mch-001',
            branch=self.branch1,
            description='Modifiée',
        )
        self.assertEqual(updated.reference, 'MCH-001')

    def test_delete_machine_success(self):
        """Suppression d'une machine via le service."""
        machine = create_machine(name='A Supprimer', reference='MCH-999', branch=self.branch1)
        machine_pk = machine.pk
        delete_machine(machine=machine)
        self.assertFalse(Machine.objects.filter(pk=machine_pk).exists())
