"""
Vues pour l'application inspections.
"""

from typing import ClassVar

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView, View

from apps.core.filters import build_filter_chips, build_sort_state, format_iso_date
from apps.core.permissions import AuthenticatedReadWriteMixin, DeletePermissionMixin
from apps.inspections.export import export_inspections_to_excel
from apps.inspections.forms import InspectionCreateForm, InspectionUpdateForm
from apps.inspections.models import Inspection
from apps.inspections.selectors import inspection_get, inspection_list
from apps.inspections.services import create_inspection, delete_inspection, update_inspection


class InspectionListView(LoginRequiredMixin, AuthenticatedReadWriteMixin, ListView):
    """Affiche la liste des inspections avec filtres."""

    model = Inspection
    template_name = 'inspections/inspection_list.html'
    context_object_name = 'inspections'
    paginate_by = 20

    SORTABLE_COLUMNS: ClassVar[dict[str, str]] = {
        'machine': 'machine__name',
        'date': 'inspection_date',
        'criticality': 'criticality',
        'duration': 'estimated_intervention_minutes',
        'created_at': 'created_at',
    }
    ALLOWED_ORDERINGS = frozenset(
        ordering for field in SORTABLE_COLUMNS.values() for ordering in (field, f'-{field}')
    )

    def _get_ordering(self) -> str:
        """Retourne le tri demandé s'il fait partie de la liste blanche."""
        ordering = self.request.GET.get('ordering', '')
        return ordering if ordering in self.ALLOWED_ORDERINGS else ''

    def get_queryset(self):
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
        criticality = self.request.GET.get('criticality')
        if criticality:
            filters['criticality'] = criticality
        has_anomaly = self.request.GET.get('has_anomaly')
        if has_anomaly:
            filters['has_anomaly'] = has_anomaly == 'true'
        search = self.request.GET.get('search')
        if search:
            filters['search'] = search
        ordering = self._get_ordering()
        if ordering:
            filters['ordering'] = ordering
        return inspection_list(filters)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.branches.models import Branch
        from apps.machines.models import Machine

        context['machines'] = Machine.objects.select_related('branch').order_by(
            'branch__name', 'name'
        )
        context['branches'] = Branch.objects.all().order_by('name')
        context['criticalities'] = Inspection.Criticality.choices
        context['selected_machine'] = self.request.GET.get('machine', '')
        context['selected_branch'] = self.request.GET.get('branch', '')
        context['date_from'] = self.request.GET.get('date_from', '')
        context['date_to'] = self.request.GET.get('date_to', '')
        context['selected_criticality'] = self.request.GET.get('criticality', '')
        context['selected_has_anomaly'] = self.request.GET.get('has_anomaly', '')
        context['search_query'] = self.request.GET.get('search', '')

        context['active_filters'] = build_filter_chips(
            self.request,
            labels={
                'search': _('Recherche'),
                'branch': _('Branche'),
                'machine': _('Machine'),
                'date_from': _('Du'),
                'date_to': _('Au'),
                'criticality': _('Criticité'),
                'has_anomaly': _('Anomalie'),
            },
            displays={
                'branch': {str(branch.pk): branch.name for branch in context['branches']},
                'machine': {
                    str(machine.pk): f'{machine.name} ({machine.reference})'
                    for machine in context['machines']
                },
                'criticality': dict(Inspection.Criticality.choices),
                'has_anomaly': {'true': _('Avec anomalie'), 'false': _('Sans anomalie')},
                'date_from': format_iso_date,
                'date_to': format_iso_date,
            },
        )
        context['sort'] = build_sort_state(
            self.request, self.SORTABLE_COLUMNS, self._get_ordering()
        )
        return context


class InspectionDetailView(LoginRequiredMixin, AuthenticatedReadWriteMixin, DetailView):
    """Affiche le détail d'une inspection."""

    model = Inspection
    template_name = 'inspections/inspection_detail.html'
    context_object_name = 'inspection'
    pk_url_kwarg = 'pk'

    def get_object(self, queryset=None):
        pk = self.kwargs.get(self.pk_url_kwarg)
        inspection = inspection_get(pk)
        if inspection is None:
            from django.http import Http404

            raise Http404('Inspection non trouvée')
        return inspection


class InspectionCreateView(LoginRequiredMixin, AuthenticatedReadWriteMixin, CreateView):
    """Crée une nouvelle inspection."""

    model = Inspection
    form_class = InspectionCreateForm
    template_name = 'inspections/inspection_form.html'
    success_url = reverse_lazy('inspections:inspection_list')

    def get_initial(self):
        """Présélectionne la machine fournie dans l'URL."""
        initial = super().get_initial()
        machine = self.request.GET.get('machine')
        if machine:
            initial['machine'] = machine
        return initial

    def form_valid(self, form):
        try:
            inspection = create_inspection(
                machine=form.cleaned_data['machine'],
                inspection_date=form.cleaned_data['inspection_date'],
                inspection_time=form.cleaned_data['inspection_time'],
                anomaly=form.cleaned_data['anomaly'],
                criticality=form.cleaned_data['criticality'],
                estimated_intervention_minutes=form.cleaned_data['estimated_intervention_minutes'],
                comment=form.cleaned_data['comment'],
                created_by=self.request.user,
            )
            messages.success(self.request, 'Inspection créée avec succès.')
            machine_id = self.request.GET.get('machine')
            if machine_id and machine_id == str(inspection.machine_id):
                return HttpResponseRedirect(inspection.machine.get_absolute_url())
            return HttpResponseRedirect(self.success_url)
        except ValidationError as e:
            form.add_error(None, e)
            return self.form_invalid(form)


class InspectionUpdateView(LoginRequiredMixin, AuthenticatedReadWriteMixin, UpdateView):
    """Modifie une inspection existante."""

    model = Inspection
    form_class = InspectionUpdateForm
    template_name = 'inspections/inspection_form.html'
    pk_url_kwarg = 'pk'

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        try:
            update_inspection(
                inspection=self.object,
                machine=form.cleaned_data['machine'],
                inspection_date=form.cleaned_data['inspection_date'],
                inspection_time=form.cleaned_data['inspection_time'],
                anomaly=form.cleaned_data['anomaly'],
                criticality=form.cleaned_data['criticality'],
                estimated_intervention_minutes=form.cleaned_data['estimated_intervention_minutes'],
                comment=form.cleaned_data['comment'],
            )
            messages.success(self.request, 'Inspection modifiée avec succès.')
            return HttpResponseRedirect(self.get_success_url())
        except ValidationError as e:
            form.add_error(None, e)
            return self.form_invalid(form)


class InspectionDeleteView(LoginRequiredMixin, DeletePermissionMixin, DeleteView):
    """Supprime une inspection."""

    model = Inspection
    template_name = 'inspections/inspection_confirm_delete.html'
    pk_url_kwarg = 'pk'
    success_url = reverse_lazy('inspections:inspection_list')

    def form_valid(self, form):
        try:
            delete_inspection(inspection=self.object)
            messages.success(self.request, 'Inspection supprimée avec succès.')
            return HttpResponseRedirect(self.get_success_url())
        except Exception as e:
            messages.error(self.request, f'Erreur lors de la suppression : {e}')
            return self.form_invalid(form)


class InspectionExportExcelView(LoginRequiredMixin, AuthenticatedReadWriteMixin, View):
    """Exporte les inspections filtrées vers Excel."""

    def get(self, request, *args, **kwargs):
        filters = {}
        machine = request.GET.get('machine')
        if machine:
            filters['machine'] = machine
        branch = request.GET.get('branch')
        if branch:
            filters['branch'] = branch
        date_from = request.GET.get('date_from')
        if date_from:
            filters['date_from'] = date_from
        date_to = request.GET.get('date_to')
        if date_to:
            filters['date_to'] = date_to
        criticality = request.GET.get('criticality')
        if criticality:
            filters['criticality'] = criticality
        has_anomaly = request.GET.get('has_anomaly')
        if has_anomaly:
            filters['has_anomaly'] = has_anomaly == 'true'
        search = request.GET.get('search')
        if search:
            filters['search'] = search

        excel_data = export_inspections_to_excel(filters if filters else None)

        response = HttpResponse(
            excel_data,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        export_id = timezone.localtime().strftime('%Y%m%d_%H%M%S_%f')
        response['Content-Disposition'] = (
            'attachment; filename="inspections_export.xlsx"; '
            f"filename*=UTF-8''inspections_export_{export_id}.xlsx"
        )
        return response
