"""
Services pour l'application branches.
Contient la logique métier pour les écritures (création, modification, suppression).
"""

from django.db import transaction

from apps.branches.models import Branch
from apps.branches.selectors import branch_exists


@transaction.atomic
def create_branch(*, name: str, description: str = '') -> Branch:
    """
    Crée une nouvelle branche.

    Args:
        name: Nom de la branche (unique, insensible à la casse)
        description: Description optionnelle

    Returns:
        La branche créée

    Raises:
        ValidationError: Si le nom existe déjà
    """
    if branch_exists(name):
        from django.core.exceptions import ValidationError

        raise ValidationError('Une branche avec ce nom existe déjà.')

    branch = Branch.objects.create(name=name.strip(), description=description)
    return branch


@transaction.atomic
def update_branch(*, branch: Branch, name: str, description: str = '') -> Branch:
    """
    Met à jour une branche existante.

    Args:
        branch: La branche à modifier
        name: Nouveau nom (unique, insensible à la casse)
        description: Nouvelle description

    Returns:
        La branche modifiée

    Raises:
        ValidationError: Si le nom existe déjà pour une autre branche
    """
    if branch_exists(name, exclude_pk=branch.pk):
        from django.core.exceptions import ValidationError

        raise ValidationError('Une branche avec ce nom existe déjà.')

    branch.name = name.strip()
    branch.description = description
    branch.save()
    return branch


@transaction.atomic
def delete_branch(*, branch: Branch) -> None:
    """
    Supprime une branche.

    Args:
        branch: La branche à supprimer

    Raises:
        ProtectedError: Si des machines sont associées à cette branche
    """
    branch.delete()
