from django.db import models
from django.urls import reverse

from apps.branches.models import Branch
from apps.core.models import TimeStampedModel


class Machine(TimeStampedModel):
    """
    Machine industrielle.
    Une machine appartient à une branche.
    """

    name = models.CharField('Nom', max_length=100)
    reference = models.CharField('Référence', max_length=50, unique=True)
    branch = models.ForeignKey(
        Branch,
        on_delete=models.PROTECT,
        related_name='machines',
        verbose_name='Branche',
    )
    description = models.TextField('Description', blank=True, default='')

    class Meta:
        verbose_name = 'Machine'
        verbose_name_plural = 'Machines'
        ordering = ('name',)

    def __str__(self):
        return f'{self.name} ({self.reference})'

    def get_absolute_url(self):
        return reverse('machines:machine_detail', kwargs={'pk': self.pk})

    def get_update_url(self):
        return reverse('machines:machine_update', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse('machines:machine_delete', kwargs={'pk': self.pk})
