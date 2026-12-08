"""
Selecteurs pour l'application branches.
Contient les requêtes de lecture optimisées.
"""

from apps.branches.models import Branch


def branch_list():
    """
    Retourne la liste de toutes les branches ordonnées par nom.
    Utilise select_related/prefetch_related si nécessaire pour éviter N+1.
    """
    return Branch.objects.all().order_by('name')


def branch_get(pk: int) -> Branch | None:
    """
    Retourne une branche par sa clé primaire.
    Retourne None si non trouvée.
    """
    return Branch.objects.filter(pk=pk).first()


def branch_exists(name: str, exclude_pk: int | None = None) -> bool:
    """
    Vérifie si une branche avec ce nom existe déjà.
    Optionnellement exclut une clé primaire (pour l'édition).
    """
    queryset = Branch.objects.filter(name__iexact=name)
    if exclude_pk is not None:
        queryset = queryset.exclude(pk=exclude_pk)
    return queryset.exists()
