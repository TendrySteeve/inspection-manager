"""
Tests pour les vues de l'application inspections.
"""

from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.branches.models import Branch
from apps.inspections.models import Inspection
from apps.machines.models import Machine

User = get_user_model()


class InspectionListViewTests(TestCase):
    """Tests pour la vue de liste des inspections."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.list_url = reverse('inspections:inspection_list')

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

    def test_inspection_list_accessible(self):
        """La liste des inspections est accessible pour un utilisateur connecté."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inspections/inspection_list.html')

    def test_inspection_list_hides_delete_for_regular_user(self):
        """Le lien de suppression n'est pas affiché aux utilisateurs standard."""
        response = self.client.get(self.list_url)
        delete_url = reverse('inspections:inspection_delete', kwargs={'pk': self.inspection1.pk})
        self.assertNotContains(response, delete_url)

    def test_inspection_list_contains_inspections(self):
        """La liste affiche les inspections créées."""
        response = self.client.get(self.list_url)
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, 'Presse')
        self.assertContains(response, 'Chariot')
        self.assertContains(response, 'Usure anormale')
        self.assertContains(response, 'Fuite')
        self.assertContains(response, 'Vibration')

    def test_inspection_list_ordering(self):
        """Les inspections sont ordonnées par date décroissante."""
        response = self.client.get(self.list_url)
        content = response.content.decode()
        # Le plus récent d'abord (format d/m/Y dans le template)
        self.assertLess(content.index('01/02/2024'), content.index('16/01/2024'))
        self.assertLess(content.index('16/01/2024'), content.index('15/01/2024'))

    def test_inspection_list_sort_ascending_by_date(self):
        """Le tri par date croissante inverse l'ordre par défaut."""
        response = self.client.get(self.list_url, {'ordering': 'inspection_date'})
        content = response.content.decode()
        self.assertLess(content.index('15/01/2024'), content.index('16/01/2024'))
        self.assertLess(content.index('16/01/2024'), content.index('01/02/2024'))

    def test_inspection_list_invalid_ordering_is_ignored(self):
        """Un tri hors liste blanche est ignoré sans erreur."""
        response = self.client.get(self.list_url, {'ordering': 'created_by__password'})
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertLess(content.index('01/02/2024'), content.index('15/01/2024'))

    def test_inspection_list_shows_active_filter_chip(self):
        """Un filtre actif est affiché sous forme de pastille retirable."""
        response = self.client.get(self.list_url, {'branch': self.branch1.pk})
        self.assertContains(response, 'filter-chip')
        self.assertContains(response, 'aria-label="Retirer le filtre Branche : Production"')

    def test_inspection_list_has_filter_panel_and_mobile_list(self):
        """Le panneau de filtres et la vue mobile en cartes sont présents."""
        response = self.client.get(self.list_url)
        self.assertContains(response, 'filter-panel')
        self.assertContains(response, 'mobile-list')
        self.assertContains(response, 'sort-link')

    def test_inspection_list_filter_by_machine(self):
        """Filtre par machine."""
        response = self.client.get(self.list_url, {'machine': self.machine1.pk})
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, 'Usure anormale')
        # Vérifier que les inspections d'autres machines ne sont PAS dans le tableau (tbody)
        # On vérifie que les lignes du tableau ne contiennent pas Presse/Chariot
        # (le formulaire de filtre les contient toujours)
        content = response.content.decode()
        # Trouver la partie tbody
        tbody_start = content.index('<tbody')
        tbody_end = content.index('</tbody>')
        tbody_content = content[tbody_start:tbody_end]
        self.assertNotIn('Presse', tbody_content)
        self.assertNotIn('Chariot', tbody_content)

    def test_inspection_list_filter_by_branch(self):
        """Filtre par branche."""
        response = self.client.get(self.list_url, {'branch': self.branch1.pk})
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, 'Presse')
        # Vérifier que les inspections d'autres branches ne sont PAS dans le tableau (tbody)
        content = response.content.decode()
        tbody_start = content.index('<tbody')
        tbody_end = content.index('</tbody>')
        tbody_content = content[tbody_start:tbody_end]
        self.assertNotIn('Chariot', tbody_content)

    def test_inspection_list_filter_by_date_from(self):
        """Filtre par date de début."""
        response = self.client.get(self.list_url, {'date_from': '2024-01-16'})
        self.assertContains(response, 'Usure anormale')
        self.assertContains(response, 'Vibration')
        self.assertNotContains(response, '15/01/2024')

    def test_inspection_list_filter_by_date_to(self):
        """Filtre par date de fin."""
        response = self.client.get(self.list_url, {'date_to': '2024-01-15'})
        self.assertNotContains(response, 'Vibration')
        self.assertContains(response, '15/01/2024')

    def test_inspection_list_filter_by_criticality(self):
        """Filtre par criticité."""
        response = self.client.get(self.list_url, {'criticality': 'HIGH'})
        self.assertContains(response, 'Usure anormale')
        self.assertNotContains(response, 'Fuite')
        self.assertNotContains(response, 'Vibration')

    def test_inspection_list_filter_has_anomaly_true(self):
        """Filtre inspections avec anomalie."""
        response = self.client.get(self.list_url, {'has_anomaly': 'true'})
        self.assertContains(response, 'Usure anormale')
        self.assertContains(response, 'Fuite')
        self.assertContains(response, 'Vibration')
        self.assertNotContains(response, 'RAS')

    def test_inspection_list_filter_has_anomaly_false(self):
        """Filtre inspections sans anomalie."""
        response = self.client.get(self.list_url, {'has_anomaly': 'false'})
        self.assertNotContains(response, 'Usure anormale')
        self.assertNotContains(response, 'Fuite')
        self.assertNotContains(response, 'Vibration')
        # Vérifier que l'inspection sans anomalie est présente
        self.assertContains(response, self.inspection1.machine.name)

    def test_inspection_list_search(self):
        """Recherche textuelle."""
        response = self.client.get(self.list_url, {'search': 'CNC'})
        self.assertContains(response, 'Tour CNC')
        content = response.content.decode()
        tbody_start = content.index('<tbody')
        tbody_end = content.index('</tbody>')
        tbody_content = content[tbody_start:tbody_end]
        self.assertNotIn('Presse', tbody_content)

        response = self.client.get(self.list_url, {'search': 'Fuite'})
        self.assertContains(response, 'Fuite')
        content = response.content.decode()
        tbody_start = content.index('<tbody')
        tbody_end = content.index('</tbody>')
        tbody_content = content[tbody_start:tbody_end]
        self.assertNotIn('Usure anormale', tbody_content)

        response = self.client.get(self.list_url, {'search': 'MCH-003'})
        self.assertContains(response, 'Chariot')
        content = response.content.decode()
        tbody_start = content.index('<tbody')
        tbody_end = content.index('</tbody>')
        tbody_content = content[tbody_start:tbody_end]
        self.assertNotIn('Tour CNC', tbody_content)

    def test_inspection_list_pagination(self):
        """La pagination fonctionne."""
        for _ in range(25):
            Inspection.objects.create(
                machine=self.machine1,
                inspection_date=date(2024, 1, 20),
                inspection_time=time(12, 0),
                created_by=self.user,
            )
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Page 1 sur 2')

    def test_inspection_list_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.list_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.list_url}')


class InspectionDetailViewTests(TestCase):
    """Tests pour la vue de détail d'une inspection."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.branch = Branch.objects.create(name='Production')
        self.machine = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch
        )
        self.inspection = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Usure anormale',
            criticality='HIGH',
            estimated_intervention_minutes=120,
            comment='Intervention planifiée',
            created_by=self.user,
        )
        self.detail_url = reverse(
            'inspections:inspection_detail', kwargs={'pk': self.inspection.pk}
        )

    def test_inspection_detail_accessible(self):
        """Le détail d'une inspection est accessible."""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inspections/inspection_detail.html')

    def test_inspection_detail_contains_info(self):
        """Le détail affiche les informations de l'inspection."""
        response = self.client.get(self.detail_url)
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, 'MCH-001')
        self.assertContains(response, '15/01/2024')
        self.assertContains(response, '10:30')
        self.assertContains(response, 'Usure anormale')
        self.assertContains(response, 'Élevée')  # get_criticality_display()
        self.assertContains(response, '120')
        self.assertContains(response, 'Intervention planifiée')
        self.assertContains(response, 'testuser')
        self.assertContains(response, 'Créée le')
        self.assertContains(response, 'Modifiée le')

    def test_inspection_detail_has_status_badge_and_cross_links(self):
        """Le détail affiche le statut et des liens vers la machine et la création."""
        response = self.client.get(self.detail_url)

        self.assertContains(response, 'Anomalie')
        self.assertContains(response, '<time datetime="2024-01-15">')
        self.assertContains(response, self.machine.get_absolute_url())
        self.assertContains(
            response,
            f'{reverse("inspections:inspection_create")}?machine={self.machine.pk}',
        )

    def test_inspection_detail_404(self):
        """Une inspection inexistante retourne 404."""
        url = reverse('inspections:inspection_detail', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_inspection_detail_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.detail_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.detail_url}')


class InspectionCreateViewTests(TestCase):
    """Tests pour la vue de création d'une inspection."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.create_url = reverse('inspections:inspection_create')
        self.branch = Branch.objects.create(name='Production')
        self.machine = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch
        )

    def test_inspection_create_get(self):
        """Le formulaire de création est accessible."""
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inspections/inspection_form.html')

    def test_inspection_create_preselects_machine_from_query(self):
        """La machine passée dans l'URL est présélectionnée."""
        response = self.client.get(self.create_url, {'machine': self.machine.pk})
        self.assertContains(response, f'<option value="{self.machine.pk}" selected>')

    def test_inspection_create_form_is_split_into_sections(self):
        """Le formulaire est organisé en sections lisibles."""
        response = self.client.get(self.create_url)
        self.assertContains(response, 'form-section')
        self.assertContains(response, 'Machine et date')
        self.assertContains(response, 'Constat')
        self.assertContains(response, 'Traitement')
        self.assertContains(response, 'Informations complémentaires')

    def test_inspection_create_form_groups_machines_by_branch(self):
        """Le sélecteur de machine regroupe les machines par branche."""
        response = self.client.get(self.create_url)
        self.assertContains(response, '<optgroup label="Production">')

    def test_inspection_create_form_loads_conditional_criticality_script(self):
        """Le script de criticité conditionnelle est chargé et le champ masqué."""
        response = self.client.get(self.create_url)
        self.assertContains(response, 'js/inspection-form.js')
        self.assertContains(response, 'data-criticality-field hidden')

    def test_inspection_create_success_without_anomaly(self):
        """Création d'une inspection valide sans anomalie."""
        response = self.client.post(
            self.create_url,
            {
                'machine': self.machine.pk,
                'inspection_date': '2024-01-15',
                'inspection_time': '10:30',
                'anomaly': '',
                'criticality': '',
                'estimated_intervention_minutes': '',
                'comment': 'RAS',
            },
        )
        self.assertRedirects(response, reverse('inspections:inspection_list'))
        self.assertTrue(Inspection.objects.filter(machine=self.machine, anomaly='').exists())
        inspection = Inspection.objects.get(machine=self.machine, anomaly='')
        self.assertEqual(inspection.inspection_date, date(2024, 1, 15))
        self.assertEqual(inspection.inspection_time, time(10, 30))
        self.assertEqual(inspection.created_by, self.user)

    def test_inspection_create_success_with_anomaly(self):
        """Création d'une inspection valide avec anomalie et criticité."""
        response = self.client.post(
            self.create_url,
            {
                'machine': self.machine.pk,
                'inspection_date': '2024-01-15',
                'inspection_time': '10:30',
                'anomaly': 'Usure anormale',
                'criticality': 'HIGH',
                'estimated_intervention_minutes': '120',
                'comment': 'Intervention planifiée',
            },
        )
        self.assertRedirects(response, reverse('inspections:inspection_list'))
        inspection = Inspection.objects.get(anomaly='Usure anormale')
        self.assertEqual(inspection.criticality, 'HIGH')
        self.assertEqual(inspection.estimated_intervention_minutes, 120)

    def test_inspection_create_anomaly_without_criticality_fails(self):
        """Échec si anomalie sans criticité."""
        response = self.client.post(
            self.create_url,
            {
                'machine': self.machine.pk,
                'inspection_date': '2024-01-15',
                'inspection_time': '10:30',
                'anomaly': 'Fuite',
                'criticality': '',
                'estimated_intervention_minutes': '',
                'comment': '',
            },
        )
        self.assertEqual(response.status_code, 200)
        # Le formulaire peut avoir plusieurs erreurs (model + form validation)
        form = response.context['form']
        self.assertIn('criticality', form.errors)
        self.assertTrue(
            any('La criticité est obligatoire' in err for err in form.errors['criticality'])
        )

    def test_inspection_create_empty_required_fields(self):
        """Échec si champs obligatoires vides."""
        response = self.client.post(
            self.create_url, {'machine': '', 'inspection_date': '', 'inspection_time': ''}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'machine', 'Ce champ est obligatoire.')
        self.assertFormError(
            response.context['form'], 'inspection_date', 'Ce champ est obligatoire.'
        )
        self.assertFormError(
            response.context['form'], 'inspection_time', 'Ce champ est obligatoire.'
        )

    def test_inspection_create_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.create_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.create_url}')


class InspectionUpdateViewTests(TestCase):
    """Tests pour la vue de modification d'une inspection."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.force_login(self.user)
        self.branch1 = Branch.objects.create(name='Production')
        self.branch2 = Branch.objects.create(name='Maintenance')
        self.machine1 = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch1
        )
        self.machine2 = Machine.objects.create(
            name='Presse', reference='MCH-002', branch=self.branch1
        )
        self.machine3 = Machine.objects.create(
            name='Chariot', reference='MCH-003', branch=self.branch2
        )
        self.inspection = Inspection.objects.create(
            machine=self.machine1,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Anomalie initiale',
            criticality='LOW',
            created_by=self.user,
        )
        self.update_url = reverse(
            'inspections:inspection_update', kwargs={'pk': self.inspection.pk}
        )

    def test_inspection_update_get(self):
        """Le formulaire de modification est accessible."""
        response = self.client.get(self.update_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inspections/inspection_form.html')

    def test_inspection_update_form_shows_criticality_when_anomaly_exists(self):
        """Le champ criticité est visible dès qu'une anomalie est enregistrée."""
        response = self.client.get(self.update_url)
        self.assertNotContains(response, 'data-criticality-field hidden')

    def test_inspection_update_success(self):
        """Modification d'une inspection valide."""
        response = self.client.post(
            self.update_url,
            {
                'machine': self.machine2.pk,
                'inspection_date': '2024-01-16',
                'inspection_time': '14:00',
                'anomaly': 'Anomalie modifiée',
                'criticality': 'HIGH',
                'estimated_intervention_minutes': '180',
                'comment': 'Modifiée',
            },
        )
        self.assertRedirects(
            response, reverse('inspections:inspection_detail', kwargs={'pk': self.inspection.pk})
        )
        self.inspection.refresh_from_db()
        self.assertEqual(self.inspection.machine, self.machine2)
        self.assertEqual(self.inspection.inspection_date, date(2024, 1, 16))
        self.assertEqual(self.inspection.inspection_time, time(14, 0))
        self.assertEqual(self.inspection.anomaly, 'Anomalie modifiée')
        self.assertEqual(self.inspection.criticality, 'HIGH')
        self.assertEqual(self.inspection.estimated_intervention_minutes, 180)
        self.assertEqual(self.inspection.comment, 'Modifiée')

    def test_inspection_update_remove_anomaly(self):
        """Modification pour retirer l'anomalie."""
        response = self.client.post(
            self.update_url,
            {
                'machine': self.machine1.pk,
                'inspection_date': '2024-01-16',
                'inspection_time': '14:00',
                'anomaly': '',
                'criticality': '',
                'estimated_intervention_minutes': '',
                'comment': 'OK maintenant',
            },
        )
        self.assertRedirects(
            response, reverse('inspections:inspection_detail', kwargs={'pk': self.inspection.pk})
        )
        self.inspection.refresh_from_db()
        self.assertEqual(self.inspection.anomaly, '')
        self.assertEqual(self.inspection.criticality, '')
        self.assertEqual(self.inspection.comment, 'OK maintenant')

    def test_inspection_update_anomaly_without_criticality_fails(self):
        """Échec si modification avec anomalie sans criticité."""
        response = self.client.post(
            self.update_url,
            {
                'machine': self.machine1.pk,
                'inspection_date': '2024-01-16',
                'inspection_time': '14:00',
                'anomaly': 'Nouvelle anomalie',
                'criticality': '',
                'estimated_intervention_minutes': '',
                'comment': '',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'],
            'criticality',
            "La criticité est obligatoire lorsqu'une anomalie est signalée.",
        )

    def test_inspection_update_404(self):
        """Modification d'une inspection inexistante retourne 404."""
        url = reverse('inspections:inspection_update', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_inspection_update_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.update_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.update_url}')


class InspectionDeleteViewTests(TestCase):
    """Tests pour la vue de suppression d'une inspection."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        self.superuser = User.objects.create_superuser(username='admin', password='testpass123')
        self.client.force_login(self.superuser)
        self.branch = Branch.objects.create(name='Production')
        self.machine = Machine.objects.create(
            name='Tour CNC', reference='MCH-001', branch=self.branch
        )
        self.inspection = Inspection.objects.create(
            machine=self.machine,
            inspection_date=date(2024, 1, 15),
            inspection_time=time(10, 30),
            anomaly='Fuite',
            criticality='CRITICAL',
            created_by=self.user,
        )
        self.delete_url = reverse(
            'inspections:inspection_delete', kwargs={'pk': self.inspection.pk}
        )

    def test_inspection_delete_get(self):
        """La page de confirmation de suppression est accessible."""
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'inspections/inspection_confirm_delete.html')
        self.assertContains(response, 'Tour CNC')
        self.assertContains(response, '15/01/2024')

    def test_inspection_delete_success(self):
        """Suppression d'une inspection."""
        inspection_pk = self.inspection.pk
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, reverse('inspections:inspection_list'))
        self.assertFalse(Inspection.objects.filter(pk=inspection_pk).exists())

    def test_inspection_delete_regular_user_forbidden(self):
        """Un utilisateur standard ne peut pas supprimer une inspection."""
        self.client.force_login(self.user)
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 403)

    def test_inspection_delete_404(self):
        """Suppression d'une inspection inexistante retourne 404."""
        url = reverse('inspections:inspection_delete', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_inspection_delete_anonymous_redirect(self):
        """Utilisateur anonyme redirigé vers login."""
        self.client.logout()
        response = self.client.get(self.delete_url)
        self.assertRedirects(response, f'{reverse("accounts:login")}?next={self.delete_url}')
