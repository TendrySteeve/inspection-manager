"""
Utilitaires de filtres et de tri pour les listes.

Ces helpers centralisent la construction des « chips » de filtres actifs et
des liens d'en-tête de tableau, afin que les vues restent courtes et que les
templates n'aient pas à recalculer les URL.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import date

from django.http import HttpRequest, QueryDict


def _url_with(request: HttpRequest, params: QueryDict) -> str:
    """Retourne l'URL courante avec la query string fournie (ou sans query)."""
    encoded = params.urlencode()
    return f'?{encoded}' if encoded else request.path


def format_iso_date(value: str) -> str:
    """Formate une date ISO (aaaa-mm-jj) au format français (jj/mm/aaaa)."""
    try:
        return date.fromisoformat(value).strftime('%d/%m/%Y')
    except ValueError:
        return value


def build_filter_chips(
    request: HttpRequest,
    labels: Mapping[str, str],
    displays: Mapping[str, Mapping[str, str] | Callable[[str], str]] | None = None,
) -> list[dict[str, str]]:
    """
    Construit la liste des filtres actifs à partir de ``request.GET``.

    Args:
        request: requête courante.
        labels: associe un paramètre GET à son libellé lisible.
        displays: associe un paramètre à une table de correspondance
            (valeur brute -> valeur affichée) ou à une fonction de formatage.

    Returns:
        Une liste de dictionnaires ``key``, ``label``, ``value`` et
        ``remove_url``. Seuls les paramètres connus et non vides sont retenus.
        Les paramètres techniques (``page``, ``ordering``) sont ignorés.
    """
    displays = displays or {}
    chips: list[dict[str, str]] = []

    for key, label in labels.items():
        display = displays.get(key)
        for raw_value in request.GET.getlist(key):
            if not raw_value:
                continue

            if callable(display):
                shown_value = display(raw_value)
            elif display is not None:
                shown_value = display.get(raw_value, raw_value)
            else:
                shown_value = raw_value

            params = request.GET.copy()
            params.pop(key, None)
            params.pop('page', None)

            chips.append(
                {
                    'key': key,
                    'label': label,
                    'value': shown_value,
                    'remove_url': _url_with(request, params),
                }
            )

    return chips


def build_sort_state(
    request: HttpRequest,
    columns: Mapping[str, str],
    current_ordering: str,
) -> dict[str, dict[str, str | bool]]:
    """
    Construit l'état de tri de chaque colonne pour les en-têtes de tableau.

    Args:
        request: requête courante.
        columns: associe une clé de colonne au champ ORM triable
            (par exemple ``{'date': 'inspection_date'}``).
        current_ordering: tri courant validé (``'champ'`` ou ``'-champ'``).

    Returns:
        Un dictionnaire ``clé -> {'url', 'aria_sort', 'active'}``.
        ``url`` pointe vers le tri inverse si la colonne est déjà triée,
        sinon vers le tri croissant. ``aria_sort`` vaut ``ascending``,
        ``descending`` ou ``none``.
    """
    state: dict[str, dict[str, str | bool]] = {}

    for key, field in columns.items():
        params = request.GET.copy()
        params.pop('page', None)

        if current_ordering == field:
            params['ordering'] = f'-{field}'
            aria_sort = 'ascending'
        elif current_ordering == f'-{field}':
            params['ordering'] = field
            aria_sort = 'descending'
        else:
            params['ordering'] = field
            aria_sort = 'none'

        state[key] = {
            'url': _url_with(request, params),
            'aria_sort': aria_sort,
            'active': aria_sort != 'none',
        }

    return state
