"""
Vues pour l'application branches.
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from apps.branches.forms import BranchCreateForm, BranchUpdateForm
from apps.branches.models import Branch
from apps.branches.selectors import branch_get, branch_list
from apps.branches.services import create_branch, delete_branch, update_branch
from apps.core.permissions import AuthenticatedReadWriteMixin, DeletePermissionMixin


class BranchListView(LoginRequiredMixin, AuthenticatedReadWriteMixin, ListView):
    """Affiche la liste des branches."""

    model = Branch
    template_name = 'branches/branch_list.html'
    context_object_name = 'branches'
    paginate_by = 20

    def get_queryset(self):
        return branch_list()


class BranchDetailView(LoginRequiredMixin, AuthenticatedReadWriteMixin, DetailView):
    """Affiche le détail d'une branche."""

    model = Branch
    template_name = 'branches/branch_detail.html'
    context_object_name = 'branch'
    pk_url_kwarg = 'pk'

    def get_object(self, queryset=None):
        pk = self.kwargs.get(self.pk_url_kwarg)
        branch = branch_get(pk)
        if branch is None:
            from django.http import Http404

            raise Http404('Branche non trouvée')
        return branch


class BranchCreateView(LoginRequiredMixin, AuthenticatedReadWriteMixin, CreateView):
    """Crée une nouvelle branche."""

    model = Branch
    form_class = BranchCreateForm
    template_name = 'branches/branch_form.html'
    success_url = reverse_lazy('branches:branch_list')

    def form_valid(self, form):
        try:
            create_branch(
                name=form.cleaned_data['name'],
                description=form.cleaned_data['description'],
            )
            messages.success(self.request, 'Branche créée avec succès.')
            return HttpResponseRedirect(self.success_url)
        except ValidationError as e:
            form.add_error(None, e)
            return self.form_invalid(form)


class BranchUpdateView(LoginRequiredMixin, AuthenticatedReadWriteMixin, UpdateView):
    """Modifie une branche existante."""

    model = Branch
    form_class = BranchUpdateForm
    template_name = 'branches/branch_form.html'
    pk_url_kwarg = 'pk'

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        try:
            update_branch(
                branch=self.object,
                name=form.cleaned_data['name'],
                description=form.cleaned_data['description'],
            )
            messages.success(self.request, 'Branche modifiée avec succès.')
            return HttpResponseRedirect(self.get_success_url())
        except ValidationError as e:
            form.add_error(None, e)
            return self.form_invalid(form)


class BranchDeleteView(LoginRequiredMixin, DeletePermissionMixin, DeleteView):
    """Supprime une branche."""

    model = Branch
    template_name = 'branches/branch_confirm_delete.html'
    pk_url_kwarg = 'pk'
    success_url = reverse_lazy('branches:branch_list')

    def form_valid(self, form):
        try:
            delete_branch(branch=self.object)
            messages.success(self.request, 'Branche supprimée avec succès.')
            return HttpResponseRedirect(self.get_success_url())
        except Exception as e:
            messages.error(self.request, f'Erreur lors de la suppression : {e}')
            return self.form_invalid(form)
