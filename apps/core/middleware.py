"""
Middleware de protection par authentification.

Toutes les vues nécessitent un utilisateur authentifié, sauf :
- La page de connexion (/accounts/login/)
- La page de déconnexion (/accounts/logout/)
- Le health check (/health/)
- L'admin Django (/admin/) - géré par Django admin
- Les fichiers statiques/media
"""

from django.shortcuts import redirect
from django.urls import reverse


class LoginRequiredMiddleware:
    """
    Middleware qui redirige vers la page de connexion
    si l'utilisateur n'est pas authentifié.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        # Préfixes exemptés (chemins statiques)
        self.exempt_prefixes = [
            '/admin',  # Couvre /admin et /admin/
            '/static/',
            '/media/',
        ]
        # Chemins exemptés exacts (calculés paresseusement via __call__)
        self._exempt_paths = None

    def _get_exempt_paths(self):
        """Calcule les chemins exemptés une seule fois (au premier appel)."""
        if self._exempt_paths is None:
            self._exempt_paths = {
                reverse('accounts:login'),
                reverse('accounts:logout'),
                reverse('health_check'),
            }
        return self._exempt_paths

    def __call__(self, request):
        # Vérifier si l'URL est exemptée
        path = request.path_info

        # Vérifier les préfixes
        for prefix in self.exempt_prefixes:
            if path.startswith(prefix):
                return self.get_response(request)

        # Vérifier les chemins exacts
        if path in self._get_exempt_paths():
            return self.get_response(request)

        # Vérifier l'authentification
        if not request.user.is_authenticated:
            login_url = reverse('accounts:login')
            return redirect(f'{login_url}?next={path}')

        return self.get_response(request)
