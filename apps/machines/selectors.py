"""
Selecteurs pour l'application machines.
Contient les requêtes de lecture optimisées.
"""

from django.db.models import Q

from apps.machines.models import Machine


def machine_list(filters: dict | None = None):
    """
    Retourne la liste des machines avec filtres optionnels.

    Args:
        filters: Dictionnaire optionnel avec clés:
            - branch: PK de la branche
            - search: recherche par nom ou référence
            - ordering: champ de tri (défaut: 'name')

    Returns:
        QuerySet de Machine
    """
    queryset = Machine.objects.select_related('branch').all()

    if filters:
        # Filtre par branche
        branch_id = filters.get('branch')
        if branch_id:
            queryset = queryset.filter(branch_id=branch_id)

        # Recherche par nom ou référence
        search = filters.get('search')
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(reference__icontains=search))

        # Tri
        ordering = filters.get('ordering', 'name')
        queryset = queryset.order_by(ordering)
    else:
        queryset = queryset.order_by('name')

    return queryset


def machine_get(pk: int) -> Machine | None:
    """
    Retourne une machine par sa clé primaire avec la branche préchargée.
    """
    return Machine.objects.select_related('branch').filter(pk=pk).first()


def machine_exists(reference: str, exclude_pk: int | None = None) -> bool:
    """
    Vérifie si une machine avec cette référence existe déjà.
    """
    queryset = Machine.objects.filter(reference__iexact=reference)
    if exclude_pk is not None:
        queryset = queryset.exclude(pk=exclude_pk)
    return queryset.exists()
