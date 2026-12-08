"""
Services pour l'application machines.
Contient la logique métier pour les écritures (création, modification, suppression).
"""

from django.db import transaction

from apps.machines.models import Machine
from apps.machines.selectors import machine_exists


@transaction.atomic
def create_machine(*, name: str, reference: str, branch, description: str = '') -> Machine:
    """
    Crée une nouvelle machine.

    Args:
        name: Nom de la machine
        reference: Référence unique (insensible à la casse)
        branch: Instance de Branch
        description: Description optionnelle

    Returns:
        La machine créée

    Raises:
        ValidationError: Si la référence existe déjà
    """
    if machine_exists(reference):
        from django.core.exceptions import ValidationError

        raise ValidationError('Une machine avec cette référence existe déjà.')

    machine = Machine.objects.create(
        name=name.strip(),
        reference=reference.strip().upper(),
        branch=branch,
        description=description,
    )
    return machine


@transaction.atomic
def update_machine(
    *, machine: Machine, name: str, reference: str, branch, description: str = ''
) -> Machine:
    """
    Met à jour une machine existante.

    Args:
        machine: La machine à modifier
        name: Nouveau nom
        reference: Nouvelle référence (unique, insensible à la casse)
        branch: Nouvelle branche
        description: Nouvelle description

    Returns:
        La machine modifiée

    Raises:
        ValidationError: Si la référence existe déjà pour une autre machine
    """
    if machine_exists(reference, exclude_pk=machine.pk):
        from django.core.exceptions import ValidationError

        raise ValidationError('Une machine avec cette référence existe déjà.')

    machine.name = name.strip()
    machine.reference = reference.strip().upper()
    machine.branch = branch
    machine.description = description
    machine.save()
    return machine


@transaction.atomic
def delete_machine(*, machine: Machine) -> None:
    """
    Supprime une machine.

    Args:
        machine: La machine à supprimer

    Raises:
        ProtectedError: Si des inspections sont associées à cette machine
    """
    machine.delete()
