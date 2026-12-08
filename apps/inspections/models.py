from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse

from apps.core.models import TimeStampedModel
from apps.machines.models import Machine


class Inspection(TimeStampedModel):
    """
    Inspection d'une machine industrielle.
    Liée à une machine (et donc à sa branche).
    """

    class Criticality(models.TextChoices):
        LOW = 'LOW', 'Faible'
        MEDIUM = 'MEDIUM', 'Moyenne'
        HIGH = 'HIGH', 'Élevée'
        CRITICAL = 'CRITICAL', 'Critique'

    machine = models.ForeignKey(
        Machine,
        on_delete=models.PROTECT,
        related_name='inspections',
        verbose_name='Machine',
    )
    inspection_date = models.DateField("Date d'inspection")
    inspection_time = models.TimeField("Heure d'inspection")
    anomaly = models.TextField('Anomalie', blank=True, default='')
    criticality = models.CharField(
        'Criticité',
        max_length=10,
        choices=Criticality.choices,
        blank=True,
        default='',
    )
    estimated_intervention_minutes = models.PositiveIntegerField(
        "Temps estimatif d'intervention (min)",
        blank=True,
        null=True,
    )
    comment = models.TextField('Commentaire', blank=True, default='')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='inspections_created',
        verbose_name='Créé par',
    )

    class Meta:
        verbose_name = 'Inspection'
        verbose_name_plural = 'Inspections'
        ordering = ('-inspection_date', '-inspection_time', '-created_at')

    def __str__(self):
        status = 'Anomalie' if self.anomaly else 'OK'
        return f'{self.machine.name} - {self.inspection_date} - {status}'

    def clean(self):
        super().clean()
        # La criticité est obligatoire si une anomalie est signalée
        if self.anomaly and not self.criticality:
            raise ValidationError(
                {'criticality': "La criticité est obligatoire lorsqu'une anomalie est signalée."}
            )

    def get_absolute_url(self):
        return reverse('inspections:inspection_detail', kwargs={'pk': self.pk})

    def get_update_url(self):
        return reverse('inspections:inspection_update', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse('inspections:inspection_delete', kwargs={'pk': self.pk})
