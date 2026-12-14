"""
Formulaires pour l'application inspections.
"""

from django import forms

from apps.inspections.models import Inspection
from apps.machines.models import Machine


class InspectionForm(forms.ModelForm):
    """Formulaire de base pour les inspections."""

    class Meta:
        model = Inspection
        fields = [
            'machine',
            'inspection_date',
            'inspection_time',
            'anomaly',
            'criticality',
            'estimated_intervention_minutes',
            'comment',
        ]
        widgets = {
            'machine': forms.Select(
                attrs={
                    'class': 'form-select',
                }
            ),
            'inspection_date': forms.DateInput(
                attrs={
                    'class': 'form-input',
                    'type': 'date',
                }
            ),
            'inspection_time': forms.TimeInput(
                attrs={
                    'class': 'form-input',
                    'type': 'time',
                }
            ),
            'anomaly': forms.Textarea(
                attrs={
                    'class': 'form-textarea',
                    'rows': 3,
                    'placeholder': "Description de l'anomalie (optionnel)",
                }
            ),
            'criticality': forms.Select(
                attrs={
                    'class': 'form-select',
                }
            ),
            'estimated_intervention_minutes': forms.NumberInput(
                attrs={
                    'class': 'form-input',
                    'min': '1',
                    'placeholder': 'Temps en minutes (optionnel)',
                }
            ),
            'comment': forms.Textarea(
                attrs={
                    'class': 'form-textarea',
                    'rows': 3,
                    'placeholder': 'Commentaire (optionnel)',
                }
            ),
        }
        labels = {
            'machine': 'Machine',
            'inspection_date': "Date d'inspection",
            'inspection_time': "Heure d'inspection",
            'anomaly': 'Anomalie',
            'criticality': 'Criticité',
            'estimated_intervention_minutes': "Temps estimatif d'intervention (min)",
            'comment': 'Commentaire',
        }
        help_texts = {
            'criticality': 'Obligatoire si une anomalie est signalée.',
            'estimated_intervention_minutes': 'Temps estimé en minutes.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ordonner les machines par branche puis nom
        self.fields['machine'].queryset = Machine.objects.select_related('branch').order_by(
            'branch__name', 'name'
        )
        # Regrouper les machines par branche dans la liste déroulante
        self.fields['machine'].choices = self._grouped_machine_choices()
        # Ajouter un choix vide pour la criticité
        self.fields['criticality'].choices = [
            ('', '--- Sélectionner ---'),
            *Inspection.Criticality.choices,
        ]
        # Rendre les champs optionnels explicites
        self.fields['anomaly'].required = False
        self.fields['criticality'].required = False
        self.fields['estimated_intervention_minutes'].required = False
        self.fields['comment'].required = False

    def _grouped_machine_choices(self) -> list[tuple]:
        """Construit les choix de machines groupés par branche (optgroups)."""
        groups: dict[str, list[tuple[int, str]]] = {}
        for machine in self.fields['machine'].queryset:
            groups.setdefault(machine.branch.name, []).append(
                (machine.pk, f'{machine.name} ({machine.reference})')
            )
        return [
            ('', '--- Sélectionner une machine ---'),
            *groups.items(),
        ]

    def clean(self):
        """Valide que la criticité est fournie si une anomalie est signalée."""
        cleaned_data = super().clean()
        anomaly = cleaned_data.get('anomaly', '').strip()
        criticality = cleaned_data.get('criticality', '').strip()

        if anomaly and not criticality:
            self.add_error(
                'criticality',
                "La criticité est obligatoire lorsqu'une anomalie est signalée.",
            )

        return cleaned_data


class InspectionCreateForm(InspectionForm):
    """Formulaire pour la création d'une inspection."""

    pass


class InspectionUpdateForm(InspectionForm):
    """Formulaire pour la modification d'une inspection."""

    pass
