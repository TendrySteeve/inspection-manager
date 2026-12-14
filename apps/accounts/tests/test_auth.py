"""
Tests d'authentification pour l'application accounts.
"""

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

User = get_user_model()


class LoginViewTests(TestCase):
    """Tests pour la vue de connexion."""

    def setUp(self):
        self.client = Client()
        self.login_url = reverse('accounts:login')
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
        )

    def test_login_page_accessible_anonymously(self):
        """La page de connexion doit être accessible sans authentification."""
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')

    def test_login_success(self):
        """Connexion réussie avec identifiants valides."""
        response = self.client.post(
            self.login_url,
            {'username': 'testuser', 'password': 'testpass123'},
        )
        # Redirection vers le dashboard après connexion
        self.assertRedirects(response, reverse('dashboard:dashboard_index'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_failure_wrong_password(self):
        """Échec de connexion avec mot de passe incorrect."""
        response = self.client.post(
            self.login_url,
            {'username': 'testuser', 'password': 'wrongpass'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        # Message d'erreur par défaut de Django (en français)
        self.assertIn(
            "Saisissez un nom d'utilisateur et un mot de passe valides",
            str(response.context['form'].errors).replace(chr(8217), "'"),
        )
        # L'erreur globale doit être visible dans la page, pas seulement dans le formulaire.
        self.assertContains(response, 'alert-error')
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_login_failure_nonexistent_user(self):
        """Échec de connexion avec utilisateur inexistant."""
        response = self.client.post(
            self.login_url,
            {'username': 'nonexistent', 'password': 'anypass'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertIn(
            "Saisissez un nom d'utilisateur et un mot de passe valides",
            str(response.context['form'].errors).replace(chr(8217), "'"),
        )

    def test_login_redirect_next_parameter(self):
        """Connexion avec paramètre next redirige vers la page demandée."""
        protected_url = reverse('dashboard:dashboard_index')
        response = self.client.post(
            f'{self.login_url}?next={protected_url}',
            {'username': 'testuser', 'password': 'testpass123'},
        )
        self.assertRedirects(response, protected_url)


class LogoutViewTests(TestCase):
    """Tests pour la vue de déconnexion."""

    def setUp(self):
        self.client = Client()
        self.logout_url = reverse('accounts:logout')
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
        )

    def test_logout_requires_post(self):
        """La déconnexion nécessite une requête POST (CSRF)."""
        self.client.force_login(self.user)
        response = self.client.get(self.logout_url)
        self.assertEqual(response.status_code, 405)  # Method Not Allowed

    def test_logout_success(self):
        """Déconnexion réussie via POST."""
        self.client.force_login(self.user)
        response = self.client.post(self.logout_url)
        self.assertRedirects(response, reverse('accounts:login'))
        # L'utilisateur n'est plus authentifié après déconnexion
        response = self.client.get(reverse('dashboard:dashboard_index'))
        self.assertRedirects(
            response,
            f'{reverse("accounts:login")}?next={reverse("dashboard:dashboard_index")}',
        )


class AuthenticationProtectionTests(TestCase):
    """Tests de protection des pages par authentification."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
        )

    def test_root_redirects_to_login_when_anonymous(self):
        """La page d'accueil redirige vers login si non authentifié."""
        response = self.client.get(reverse('dashboard:dashboard_index'))
        self.assertRedirects(
            response,
            f'{reverse("accounts:login")}?next={reverse("dashboard:dashboard_index")}',
        )

    def test_root_accessible_when_authenticated(self):
        """La page d'accueil est accessible si authentifié."""
        self.client.force_login(self.user)
        response = self.client.get(reverse('dashboard:dashboard_index'))
        self.assertEqual(response.status_code, 200)

    def test_health_check_accessible_anonymously(self):
        """Le health check est accessible sans authentification."""
        response = self.client.get(reverse('health_check'))
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {'status': 'ok'})

    def test_login_page_accessible_anonymously(self):
        """La page de login est accessible sans authentification."""
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)

    def test_logout_page_accessible_anonymously(self):
        """La page de logout est accessible sans authentification (mais POST requis)."""
        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 405)  # Method Not Allowed, pas redirect login

    def test_admin_accessible_anonymously(self):
        """L'admin Django est accessible (géré par Django admin)."""
        response = self.client.get('/admin/', follow=True)
        # L'admin Django a son propre système d'auth et redirige vers /admin/login/
        # On vérifie qu'on ne redirige pas vers NOTRE page de login (/accounts/login/)
        self.assertTrue(response.redirect_chain[0][0].startswith('/admin/login/'))
        self.assertEqual(response.status_code, 200)
