"""
Formulaires pour l'application machines.
"""

from django import forms

from apps.machines.models import Machine
from apps.machines.selectors import machine_exists


class MachineForm(forms.ModelForm):
    """Formulaire de base pour les machines."""

    class Meta:
        model = Machine
        fields = ['name', 'reference', 'branch', 'description']
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': 'form-input',
                    'placeholder': 'Nom de la machine',
                }
            ),
            'reference': forms.TextInput(
                attrs={
                    'class': 'form-input',
                    'placeholder': 'Référence unique (ex: MCH-001)',
                }
            ),
            'branch': forms.Select(
                attrs={
                    'class': 'form-select',
                }
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-textarea',
                    'rows': 4,
                    'placeholder': 'Description (optionnel)',
                }
            ),
        }
        labels = {
            'name': 'Nom',
            'reference': 'Référence',
            'branch': 'Branche',
            'description': 'Description',
        }
        help_texts = {
            'reference': 'La référence doit être unique.',
        }

    def clean_reference(self):
        """Valide l'unicité de la référence (insensible à la casse)."""
        reference = self.cleaned_data['reference'].strip().upper()
        exclude_pk = self.instance.pk if self.instance.pk else None
        if machine_exists(reference, exclude_pk=exclude_pk):
            raise forms.ValidationError('Une machine avec cette référence existe déjà.')
        return reference


class MachineCreateForm(MachineForm):
    """Formulaire pour la création d'une machine."""

    pass


class MachineUpdateForm(MachineForm):
    """Formulaire pour la modification d'une machine."""

    pass
