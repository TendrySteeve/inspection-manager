"""
Services pour l'application inspections.
Contient la logique métier pour les écritures (création, modification, suppression).
"""

from django.db import transaction

from apps.inspections.models import Inspection


@transaction.atomic
def create_inspection(
    *,
    machine,
    inspection_date,
    inspection_time,
    anomaly: str = '',
    criticality: str = '',
    estimated_intervention_minutes: int | None = None,
    comment: str = '',
    created_by,
) -> Inspection:
    """
    Crée une nouvelle inspection.

    Args:
        machine: Instance de Machine
        inspection_date: Date de l'inspection
        inspection_time: Heure de l'inspection
        anomaly: Description de l'anomalie (optionnel)
        criticality: Niveau de criticité (requis si anomaly est fourni)
        estimated_intervention_minutes: Temps estimatif d'intervention en minutes (optionnel)
        comment: Commentaire (optionnel)
        created_by: Utilisateur créateur

    Returns:
        L'inspection créée

    Raises:
        ValidationError: Si les règles de validation ne sont pas respectées
    """
    inspection = Inspection.objects.create(
        machine=machine,
        inspection_date=inspection_date,
        inspection_time=inspection_time,
        anomaly=anomaly.strip() if anomaly else '',
        criticality=criticality.strip().upper() if criticality else '',
        estimated_intervention_minutes=estimated_intervention_minutes,
        comment=comment.strip() if comment else '',
        created_by=created_by,
    )
    # Le model.clean() valide que criticality est présent si anomaly est fourni
    inspection.full_clean()
    return inspection


@transaction.atomic
def update_inspection(
    *,
    inspection: Inspection,
    machine,
    inspection_date,
    inspection_time,
    anomaly: str = '',
    criticality: str = '',
    estimated_intervention_minutes: int | None = None,
    comment: str = '',
) -> Inspection:
    """
    Met à jour une inspection existante.

    Args:
        inspection: L'inspection à modifier
        machine: Nouvelle machine
        inspection_date: Nouvelle date
        inspection_time: Nouvelle heure
        anomaly: Nouvelle anomalie (optionnel)
        criticality: Nouvelle criticité (requis si anomaly est fourni)
        estimated_intervention_minutes: Nouveau temps estimatif (optionnel)
        comment: Nouveau commentaire (optionnel)

    Returns:
        L'inspection modifiée

    Raises:
        ValidationError: Si les règles de validation ne sont pas respectées
    """
    inspection.machine = machine
    inspection.inspection_date = inspection_date
    inspection.inspection_time = inspection_time
    inspection.anomaly = anomaly.strip() if anomaly else ''
    inspection.criticality = criticality.strip().upper() if criticality else ''
    inspection.estimated_intervention_minutes = estimated_intervention_minutes
    inspection.comment = comment.strip() if comment else ''
    inspection.full_clean()
    inspection.save()
    return inspection


@transaction.atomic
def delete_inspection(*, inspection: Inspection) -> None:
    """
    Supprime une inspection.

    Args:
        inspection: L'inspection à supprimer
    """
    inspection.delete()
