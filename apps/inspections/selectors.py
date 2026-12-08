"""
Selecteurs pour l'application inspections.
Contient les requêtes de lecture optimisées.
"""

from datetime import date

from django.db.models import Q

from apps.inspections.models import Inspection


def inspection_list(filters: dict | None = None):
    """
    Retourne la liste des inspections avec filtres optionnels.

    Args:
        filters: Dictionnaire optionnel avec clés:
            - machine: PK de la machine
            - branch: PK de la branche (via machine__branch)
            - date_from: date de début (inclus)
            - date_to: date de fin (inclus)
            - criticality: niveau de criticité (LOW, MEDIUM, HIGH, CRITICAL)
            - has_anomaly: True/False pour filtrer les inspections avec/sans anomalie
            - ordering: champ de tri (défaut: '-inspection_date', '-inspection_time')

    Returns:
        QuerySet d'Inspection
    """
    queryset = Inspection.objects.select_related('machine__branch', 'created_by').all()

    if filters:
        # Filtre par machine
        machine_id = filters.get('machine')
        if machine_id:
            queryset = queryset.filter(machine_id=machine_id)

        # Filtre par branche
        branch_id = filters.get('branch')
        if branch_id:
            queryset = queryset.filter(machine__branch_id=branch_id)

        # Filtre par période
        date_from = filters.get('date_from')
        if date_from:
            if isinstance(date_from, str):
                date_from = date.fromisoformat(date_from)
            queryset = queryset.filter(inspection_date__gte=date_from)

        date_to = filters.get('date_to')
        if date_to:
            if isinstance(date_to, str):
                date_to = date.fromisoformat(date_to)
            queryset = queryset.filter(inspection_date__lte=date_to)

        # Filtre par criticité
        criticality = filters.get('criticality')
        if criticality:
            queryset = queryset.filter(criticality=criticality)

        # Filtre par présence d'anomalie
        has_anomaly = filters.get('has_anomaly')
        if has_anomaly is not None:
            if has_anomaly:
                queryset = queryset.exclude(anomaly='')
            else:
                queryset = queryset.filter(anomaly='')

        # Recherche textuelle
        search = filters.get('search')
        if search:
            queryset = queryset.filter(
                Q(machine__name__icontains=search)
                | Q(machine__reference__icontains=search)
                | Q(anomaly__icontains=search)
                | Q(comment__icontains=search)
            )

        # Tri
        ordering = filters.get('ordering')
        if ordering is None:
            ordering = ['-inspection_date', '-inspection_time', '-created_at']
        elif isinstance(ordering, str):
            ordering = [ordering]
        queryset = queryset.order_by(*ordering)
    else:
        queryset = queryset.order_by('-inspection_date', '-inspection_time', '-created_at')

    return queryset


def inspection_get(pk: int) -> Inspection | None:
    """
    Retourne une inspection par sa clé primaire avec relations préchargées.
    """
    return Inspection.objects.select_related('machine__branch', 'created_by').filter(pk=pk).first()


def inspection_stats(filters: dict | None = None):
    """
    Retourne des statistiques agrégées sur les inspections.
    Utilise les mêmes filtres que inspection_list.
    """
    from django.db.models import Avg, Count, Sum

    queryset = inspection_list(filters)

    stats = queryset.aggregate(
        total_inspections=Count('id'),
        total_anomalies=Count('id', filter=~Q(anomaly='')),
        avg_intervention_time=Avg('estimated_intervention_minutes'),
        total_intervention_time=Sum('estimated_intervention_minutes'),
    )

    # Répartition par criticité
    criticality_stats = (
        queryset.exclude(criticality='')
        .values('criticality')
        .annotate(count=Count('id'))
        .order_by('criticality')
    )

    # Répartition par branche
    branch_stats = (
        queryset.values('machine__branch__name').annotate(count=Count('id')).order_by('-count')
    )

    # Top machines par anomalies
    top_machines = (
        queryset.exclude(anomaly='')
        .values('machine__name', 'machine__reference')
        .annotate(anomaly_count=Count('id'))
        .order_by('-anomaly_count')[:10]
    )

    return {
        'totals': stats,
        'by_criticality': list(criticality_stats),
        'by_branch': list(branch_stats),
        'top_machines': list(top_machines),
    }
