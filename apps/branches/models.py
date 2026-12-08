from django.db import models
from django.urls import reverse

from apps.core.models import TimeStampedModel


class Branch(TimeStampedModel):
    """
    Branche de l'entreprise.
    Une branche contient plusieurs machines.
    """

    name = models.CharField('Nom', max_length=100, unique=True)
    description = models.TextField('Description', blank=True, default='')

    class Meta:
        verbose_name = 'Branche'
        verbose_name_plural = 'Branches'
        ordering = ('name',)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('branches:branch_detail', kwargs={'pk': self.pk})

    def get_update_url(self):
        return reverse('branches:branch_update', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse('branches:branch_delete', kwargs={'pk': self.pk})
