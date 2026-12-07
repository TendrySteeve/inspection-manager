"""
Mixins de permissions pour les vues.

Selon D-02 :
- Tout utilisateur authentifié : lecture (list, detail) + écriture (create, update)
- Seul l'administrateur (superuser) : suppression (delete) + gestion des utilisateurs
"""

from django.contrib.auth.mixins import AccessMixin
from django.core.exceptions import PermissionDenied


class AuthenticatedReadWriteMixin(AccessMixin):
    """
    Mixin pour les vues nécessitant un utilisateur authentifié.
    Permet la lecture et l'écriture (create, update) à tout utilisateur connecté.
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        return super().dispatch(request, *args, **kwargs)


class SuperuserRequiredMixin(AccessMixin):
    """
    Mixin pour les vues réservées aux superutilisateurs (administrateurs).
    Utilisé pour : suppression, gestion des utilisateurs.
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_superuser:
            raise PermissionDenied("Accès réservé aux administrateurs.")
        return super().dispatch(request, *args, **kwargs)


class DeletePermissionMixin(AccessMixin):
    """
    Mixin pour les vues de suppression.
    Seul un superuser peut supprimer.
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_superuser:
            raise PermissionDenied("Seul un administrateur peut supprimer.")
        return super().dispatch(request, *args, **kwargs)
