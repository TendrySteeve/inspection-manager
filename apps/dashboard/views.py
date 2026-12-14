"""
Vues pour l'application dashboard.
"""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.translation import gettext as _
from django.views.generic import TemplateView

from apps.core.filters import build_filter_chips, format_iso_date
from apps.core.permissions import AuthenticatedReadWriteMixin
from apps.dashboard.selectors import get_dashboard_data


class DashboardIndexView(LoginRequiredMixin, AuthenticatedReadWriteMixin, TemplateView):
    """Affiche le tableau de bord avec statistiques et graphiques."""

    template_name = 'dashboard/dashboard_index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Récupérer les filtres de la requête
        filters = {}
        machine = self.request.GET.get('machine')
        if machine:
            filters['machine'] = machine
        branch = self.request.GET.get('branch')
        if branch:
            filters['branch'] = branch
        date_from = self.request.GET.get('date_from')
        if date_from:
            filters['date_from'] = date_from
        date_to = self.request.GET.get('date_to')
        if date_to:
            filters['date_to'] = date_to

        # Récupérer toutes les données du dashboard
        dashboard_data = get_dashboard_data(filters if filters else None)

        context.update(dashboard_data)
        context['filters'] = filters

        # Données pour les filtres dans le template
        from apps.branches.models import Branch
        from apps.machines.models import Machine

        context['machines'] = Machine.objects.select_related('branch').order_by(
            'branch__name', 'name'
        )
        context['branches'] = Branch.objects.all().order_by('name')
        context['selected_machine'] = machine or ''
        context['selected_branch'] = branch or ''
        context['date_from'] = date_from or ''
        context['date_to'] = date_to or ''

        context['active_filters'] = build_filter_chips(
            self.request,
            labels={
                'branch': _('Branche'),
                'machine': _('Machine'),
                'date_from': _('Du'),
                'date_to': _('Au'),
            },
            displays={
                'branch': {str(item.pk): item.name for item in context['branches']},
                'machine': {
                    str(item.pk): f'{item.name} ({item.reference})' for item in context['machines']
                },
                'date_from': format_iso_date,
                'date_to': format_iso_date,
            },
        )

        return context
