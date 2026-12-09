"""
Selecteurs pour l'application dashboard.
Contient les requêtes d'agrégation pour les statistiques.
"""

from datetime import date

from django.db.models import Avg, Count, Q, Sum
from django.db.models.functions import TruncMonth

from apps.inspections.models import Inspection


def get_dashboard_stats(filters: dict | None = None) -> dict:
    """
    Retourne les statistiques principales pour le tableau de bord.

    Args:
        filters: Filtres optionnels (même format que inspection_list)

    Returns:
        Dictionnaire avec les statistiques
    """
    queryset = Inspection.objects.all()

    if filters:
        machine_id = filters.get('machine')
        if machine_id:
            queryset = queryset.filter(machine_id=machine_id)

        branch_id = filters.get('branch')
        if branch_id:
            queryset = queryset.filter(machine__branch_id=branch_id)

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

    # Indicateurs de base
    totals = queryset.aggregate(
        total_inspections=Count('id'),
        total_anomalies=Count('id', filter=~Q(anomaly='')),
        avg_intervention_time=Avg('estimated_intervention_minutes'),
        total_intervention_time=Sum('estimated_intervention_minutes'),
    )

    return {
        'totals': totals,
    }


def get_anomalies_by_criticality(filters: dict | None = None) -> list:
    """
    Retourne la répartition des anomalies par criticité.

    Args:
        filters: Filtres optionnels

    Returns:
        Liste de dicts {criticality, count, label}
    """
    queryset = Inspection.objects.exclude(anomaly='').exclude(criticality='')

    if filters:
        machine_id = filters.get('machine')
        if machine_id:
            queryset = queryset.filter(machine_id=machine_id)

        branch_id = filters.get('branch')
        if branch_id:
            queryset = queryset.filter(machine__branch_id=branch_id)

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

    data = queryset.values('criticality').annotate(count=Count('id')).order_by('criticality')

    # Mapping pour les labels
    criticality_labels = dict(Inspection.Criticality.choices)

    return [
        {
            'criticality': item['criticality'],
            'label': criticality_labels.get(item['criticality'], item['criticality']),
            'count': item['count'],
        }
        for item in data
    ]


def get_inspections_by_branch(filters: dict | None = None) -> list:
    """
    Retourne la répartition des inspections par branche.

    Args:
        filters: Filtres optionnels

    Returns:
        Liste de dicts {branch_name, count}
    """
    queryset = Inspection.objects.all()

    if filters:
        machine_id = filters.get('machine')
        if machine_id:
            queryset = queryset.filter(machine_id=machine_id)

        branch_id = filters.get('branch')
        if branch_id:
            queryset = queryset.filter(machine__branch_id=branch_id)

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

    data = queryset.values('machine__branch__name').annotate(count=Count('id')).order_by('-count')

    return [
        {
            'branch_name': item['machine__branch__name'] or 'Sans branche',
            'count': item['count'],
        }
        for item in data
    ]


def get_top_machines_by_anomalies(filters: dict | None = None, limit: int = 10) -> list:
    """
    Retourne les machines ayant le plus d'anomalies.

    Args:
        filters: Filtres optionnels
        limit: Nombre maximum de machines à retourner

    Returns:
        Liste de dicts {machine_name, machine_reference, branch_name, anomaly_count}
    """
    queryset = Inspection.objects.exclude(anomaly='')

    if filters:
        machine_id = filters.get('machine')
        if machine_id:
            queryset = queryset.filter(machine_id=machine_id)

        branch_id = filters.get('branch')
        if branch_id:
            queryset = queryset.filter(machine__branch_id=branch_id)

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

    data = (
        queryset.values('machine__name', 'machine__reference', 'machine__branch__name')
        .annotate(anomaly_count=Count('id'))
        .order_by('-anomaly_count')[:limit]
    )

    return [
        {
            'machine_name': item['machine__name'],
            'machine_reference': item['machine__reference'],
            'branch_name': item['machine__branch__name'] or 'Sans branche',
            'anomaly_count': item['anomaly_count'],
        }
        for item in data
    ]


def get_inspections_by_month(filters: dict | None = None) -> list:
    """
    Retourne l'évolution du nombre d'inspections par mois.

    Args:
        filters: Filtres optionnels

    Returns:
        Liste de dicts {month, total_inspections, total_anomalies}
    """
    queryset = Inspection.objects.all()

    if filters:
        machine_id = filters.get('machine')
        if machine_id:
            queryset = queryset.filter(machine_id=machine_id)

        branch_id = filters.get('branch')
        if branch_id:
            queryset = queryset.filter(machine__branch_id=branch_id)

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

    data = (
        queryset.annotate(month=TruncMonth('inspection_date'))
        .values('month')
        .annotate(
            total_inspections=Count('id'),
            total_anomalies=Count('id', filter=~Q(anomaly='')),
        )
        .order_by('month')
    )

    return [
        {
            'month': item['month'].strftime('%Y-%m') if item['month'] else None,
            'month_label': item['month'].strftime('%m/%Y') if item['month'] else None,
            'total_inspections': item['total_inspections'],
            'total_anomalies': item['total_anomalies'],
        }
        for item in data
    ]


def get_intervention_time_stats(filters: dict | None = None) -> dict:
    """
    Retourne les statistiques sur les temps d'intervention.

    Args:
        filters: Filtres optionnels

    Returns:
        Dictionnaire avec stats par criticité et global
    """
    queryset = Inspection.objects.exclude(estimated_intervention_minutes__isnull=True)

    if filters:
        machine_id = filters.get('machine')
        if machine_id:
            queryset = queryset.filter(machine_id=machine_id)

        branch_id = filters.get('branch')
        if branch_id:
            queryset = queryset.filter(machine__branch_id=branch_id)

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

    # Global
    global_stats = queryset.aggregate(
        avg_time=Avg('estimated_intervention_minutes'),
        total_time=Sum('estimated_intervention_minutes'),
        count=Count('id'),
    )

    # Par criticité
    by_criticality = (
        queryset.exclude(criticality='')
        .values('criticality')
        .annotate(
            avg_time=Avg('estimated_intervention_minutes'),
            total_time=Sum('estimated_intervention_minutes'),
            count=Count('id'),
        )
        .order_by('criticality')
    )

    criticality_labels = dict(Inspection.Criticality.choices)

    return {
        'global': global_stats,
        'by_criticality': [
            {
                'criticality': item['criticality'],
                'label': criticality_labels.get(item['criticality'], item['criticality']),
                'avg_time': round(item['avg_time']) if item['avg_time'] else None,
                'total_time': item['total_time'],
                'count': item['count'],
            }
            for item in by_criticality
        ],
    }


def get_dashboard_data(filters: dict | None = None) -> dict:
    """
    Retourne toutes les données pour le tableau de bord en une fois.
    Utilisé par la vue pour éviter les appels multiples.

    Args:
        filters: Filtres optionnels

    Returns:
        Dictionnaire complet avec toutes les stats
    """
    return {
        'totals': get_dashboard_stats(filters)['totals'],
        'anomalies_by_criticality': get_anomalies_by_criticality(filters),
        'inspections_by_branch': get_inspections_by_branch(filters),
        'top_machines': get_top_machines_by_anomalies(filters),
        'inspections_by_month': get_inspections_by_month(filters),
        'intervention_time_stats': get_intervention_time_stats(filters),
    }
