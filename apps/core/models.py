from django.db import models


class TimeStampedModel(models.Model):
    """
    Modèle abstrait ajoutant les champs created_at et updated_at.
    Toutes les entités du projet doivent hériter de cette classe.
    """

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Mis à jour le")

    class Meta:
        abstract = True
        ordering = ("-created_at",)
