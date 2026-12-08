"""
Formulaires pour l'application branches.
"""

from django import forms

from apps.branches.models import Branch
from apps.branches.selectors import branch_exists


class BranchForm(forms.ModelForm):
    """Formulaire de base pour les branches."""

    class Meta:
        model = Branch
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': 'form-input',
                    'placeholder': 'Nom de la branche',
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
            'description': 'Description',
        }
        help_texts = {
            'name': 'Le nom doit être unique.',
        }

    def clean_name(self):
        """Valide l'unicité du nom (insensible à la casse)."""
        name = self.cleaned_data['name'].strip()
        exclude_pk = self.instance.pk if self.instance.pk else None
        if branch_exists(name, exclude_pk=exclude_pk):
            raise forms.ValidationError('Une branche avec ce nom existe déjà.')
        return name


class BranchCreateForm(BranchForm):
    """Formulaire pour la création d'une branche."""

    pass


class BranchUpdateForm(BranchForm):
    """Formulaire pour la modification d'une branche."""

    pass
