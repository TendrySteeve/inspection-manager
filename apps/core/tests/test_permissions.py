"""
Tests pour les mixins de permissions (core/permissions.py).
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from django.views import View

from apps.core.permissions import (
    AuthenticatedReadWriteMixin,
    DeletePermissionMixin,
    SuperuserRequiredMixin,
)

User = get_user_model()


class DummyView(AuthenticatedReadWriteMixin, View):
    """Vue factice pour tester AuthenticatedReadWriteMixin."""

    def get(self, request):
        return HttpResponse("OK")


class DummySuperuserView(SuperuserRequiredMixin, View):
    """Vue factice pour tester SuperuserRequiredMixin."""

    def get(self, request):
        return HttpResponse("OK")


class DummyDeleteView(DeletePermissionMixin, View):
    """Vue factice pour tester DeletePermissionMixin."""

    def post(self, request):
        return HttpResponse("OK")


class AuthenticatedReadWriteMixinTests(TestCase):
    """Tests pour AuthenticatedReadWriteMixin."""

    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username="user", password="pass")
        self.anonymous = AnonymousUser()
        self.view = DummyView.as_view()

    def test_anonymous_user_redirected(self):
        """Utilisateur anonyme redirigé vers login."""
        request = self.factory.get("/test/")
        request.user = self.anonymous
        response = self.view(request)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_authenticated_user_allowed(self):
        """Utilisateur authentifié autorisé."""
        request = self.factory.get("/test/")
        request.user = self.user
        response = self.view(request)
        self.assertEqual(response.content.decode(), "OK")


class SuperuserRequiredMixinTests(TestCase):
    """Tests pour SuperuserRequiredMixin."""

    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username="user", password="pass")
        self.superuser = User.objects.create_superuser(
            username="admin", password="pass"
        )
        self.anonymous = AnonymousUser()
        self.view = DummySuperuserView.as_view()

    def test_anonymous_user_redirected(self):
        """Utilisateur anonyme redirigé vers login."""
        request = self.factory.get("/test/")
        request.user = self.anonymous
        response = self.view(request)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_regular_user_forbidden(self):
        """Utilisateur standard reçoit PermissionDenied."""
        request = self.factory.get("/test/")
        request.user = self.user
        with self.assertRaises(PermissionDenied):
            self.view(request)

    def test_superuser_allowed(self):
        """Superutilisateur autorisé."""
        request = self.factory.get("/test/")
        request.user = self.superuser
        response = self.view(request)
        self.assertEqual(response.content.decode(), "OK")


class DeletePermissionMixinTests(TestCase):
    """Tests pour DeletePermissionMixin."""

    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username="user", password="pass")
        self.superuser = User.objects.create_superuser(
            username="admin", password="pass"
        )
        self.anonymous = AnonymousUser()
        self.view = DummyDeleteView.as_view()

    def test_anonymous_user_redirected(self):
        """Utilisateur anonyme redirigé vers login."""
        request = self.factory.post("/test/")
        request.user = self.anonymous
        response = self.view(request)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_regular_user_forbidden(self):
        """Utilisateur standard reçoit PermissionDenied."""
        request = self.factory.post("/test/")
        request.user = self.user
        with self.assertRaises(PermissionDenied):
            self.view(request)

    def test_superuser_allowed(self):
        """Superutilisateur autorisé."""
        request = self.factory.post("/test/")
        request.user = self.superuser
        response = self.view(request)
        self.assertEqual(response.content.decode(), "OK")
