"""
Vues pour l'application machines.
"""

from typing import ClassVar

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.utils.translation import gettext as _
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from apps.core.filters import build_filter_chips, build_sort_state
from apps.core.permissions import AuthenticatedReadWriteMixin, DeletePermissionMixin
from apps.machines.forms import MachineCreateForm, MachineUpdateForm
from apps.machines.models import Machine
from apps.machines.selectors import machine_get, machine_list
from apps.machines.services import create_machine, delete_machine, update_machine


class MachineListView(LoginRequiredMixin, AuthenticatedReadWriteMixin, ListView):
    """Affiche la liste des machines avec filtres."""

    model = Machine
    template_name = 'machines/machine_list.html'
    context_object_name = 'machines'
    paginate_by = 20

    SORTABLE_COLUMNS: ClassVar[dict[str, str]] = {
        'name': 'name',
        'reference': 'reference',
        'branch': 'branch__name',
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
        branch = self.request.GET.get('branch')
        if branch:
            filters['branch'] = branch
        search = self.request.GET.get('search')
        if search:
            filters['search'] = search
        ordering = self._get_ordering()
        if ordering:
            filters['ordering'] = ordering
        return machine_list(filters)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.branches.models import Branch

        context['branches'] = Branch.objects.all().order_by('name')
        context['selected_branch'] = self.request.GET.get('branch', '')
        context['search_query'] = self.request.GET.get('search', '')
        context['active_filters'] = build_filter_chips(
            self.request,
            labels={'search': _('Recherche'), 'branch': _('Branche')},
            displays={
                'branch': {str(branch.pk): branch.name for branch in context['branches']},
            },
        )
        context['sort'] = build_sort_state(
            self.request, self.SORTABLE_COLUMNS, self._get_ordering()
        )
        return context


class MachineDetailView(LoginRequiredMixin, AuthenticatedReadWriteMixin, DetailView):
    """Affiche le détail d'une machine."""

    model = Machine
    template_name = 'machines/machine_detail.html'
    context_object_name = 'machine'
    pk_url_kwarg = 'pk'

    def get_object(self, queryset=None):
        pk = self.kwargs.get(self.pk_url_kwarg)
        machine = machine_get(pk)
        if machine is None:
            from django.http import Http404

            raise Http404('Machine non trouvée')
        return machine

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        inspections = self.object.inspections.all()
        stats = inspections.aggregate(
            total=Count('pk'),
            anomalies=Count('pk', filter=~Q(anomaly='')),
        )
        recent_inspections = list(inspections[:5])

        context['inspection_count'] = stats['total']
        context['anomaly_count'] = stats['anomalies']
        context['recent_inspections'] = recent_inspections
        context['last_inspection'] = recent_inspections[0] if recent_inspections else None
        return context


class MachineCreateView(LoginRequiredMixin, AuthenticatedReadWriteMixin, CreateView):
    """Crée une nouvelle machine."""

    model = Machine
    form_class = MachineCreateForm
    template_name = 'machines/machine_form.html'
    success_url = reverse_lazy('machines:machine_list')

    def get_initial(self):
        """Présélectionne la branche fournie dans l'URL."""
        initial = super().get_initial()
        branch = self.request.GET.get('branch')
        if branch:
            initial['branch'] = branch
        return initial

    def form_valid(self, form):
        try:
            machine = create_machine(
                name=form.cleaned_data['name'],
                reference=form.cleaned_data['reference'],
                branch=form.cleaned_data['branch'],
                description=form.cleaned_data['description'],
            )
            messages.success(self.request, 'Machine créée avec succès.')
            branch_id = self.request.GET.get('branch')
            if branch_id and branch_id == str(machine.branch_id):
                return HttpResponseRedirect(machine.branch.get_absolute_url())
            return HttpResponseRedirect(self.success_url)
        except ValidationError as e:
            form.add_error(None, e)
            return self.form_invalid(form)


class MachineUpdateView(LoginRequiredMixin, AuthenticatedReadWriteMixin, UpdateView):
    """Modifie une machine existante."""

    model = Machine
    form_class = MachineUpdateForm
    template_name = 'machines/machine_form.html'
    pk_url_kwarg = 'pk'

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        try:
            update_machine(
                machine=self.object,
                name=form.cleaned_data['name'],
                reference=form.cleaned_data['reference'],
                branch=form.cleaned_data['branch'],
                description=form.cleaned_data['description'],
            )
            messages.success(self.request, 'Machine modifiée avec succès.')
            return HttpResponseRedirect(self.get_success_url())
        except ValidationError as e:
            form.add_error(None, e)
            return self.form_invalid(form)


class MachineDeleteView(LoginRequiredMixin, DeletePermissionMixin, DeleteView):
    """Supprime une machine."""

    model = Machine
    template_name = 'machines/machine_confirm_delete.html'
    pk_url_kwarg = 'pk'
    success_url = reverse_lazy('machines:machine_list')

    def form_valid(self, form):
        try:
            delete_machine(machine=self.object)
            messages.success(self.request, 'Machine supprimée avec succès.')
            return HttpResponseRedirect(self.get_success_url())
        except Exception as e:
            messages.error(self.request, f'Erreur lors de la suppression : {e}')
            return self.form_invalid(form)
