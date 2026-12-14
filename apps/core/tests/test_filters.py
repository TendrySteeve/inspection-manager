"""
Tests pour les utilitaires de filtres et de tri (core/filters.py).
"""

from django.test import RequestFactory, SimpleTestCase

from apps.core.filters import build_filter_chips, build_sort_state, format_iso_date


class FormatIsoDateTests(SimpleTestCase):
    """Tests de formatage des dates ISO."""

    def test_valid_date_is_formatted_in_french(self):
        self.assertEqual(format_iso_date('2024-03-09'), '09/03/2024')

    def test_invalid_date_is_returned_unchanged(self):
        self.assertEqual(format_iso_date('pas-une-date'), 'pas-une-date')


class BuildFilterChipsTests(SimpleTestCase):
    """Tests de construction des filtres actifs."""

    def setUp(self):
        self.factory = RequestFactory()

    def test_no_filter_returns_empty_list(self):
        request = self.factory.get('/inspections/')
        self.assertEqual(build_filter_chips(request, {'branch': 'Branche'}), [])

    def test_empty_value_is_ignored(self):
        request = self.factory.get('/inspections/', {'branch': ''})
        self.assertEqual(build_filter_chips(request, {'branch': 'Branche'}), [])

    def test_chip_contains_label_value_and_remove_url(self):
        request = self.factory.get('/inspections/', {'branch': '4', 'search': 'fuite'})
        chips = build_filter_chips(
            request,
            {'branch': 'Branche', 'search': 'Recherche'},
            {'branch': {'4': 'Production'}},
        )

        self.assertEqual(len(chips), 2)
        branch_chip = next(chip for chip in chips if chip['key'] == 'branch')
        self.assertEqual(branch_chip['label'], 'Branche')
        self.assertEqual(branch_chip['value'], 'Production')
        self.assertEqual(branch_chip['remove_url'], '?search=fuite')

    def test_remove_url_drops_pagination(self):
        request = self.factory.get('/inspections/', {'branch': '4', 'search': 'fuite', 'page': '2'})
        chips = build_filter_chips(request, {'search': 'Recherche'})
        self.assertEqual(chips[0]['remove_url'], '?branch=4')

    def test_remove_last_filter_returns_path_only(self):
        request = self.factory.get('/inspections/', {'branch': '4'})
        chips = build_filter_chips(request, {'branch': 'Branche'})
        self.assertEqual(chips[0]['remove_url'], '/inspections/')

    def test_display_can_be_a_callable(self):
        request = self.factory.get('/inspections/', {'date_from': '2024-03-09'})
        chips = build_filter_chips(
            request,
            {'date_from': 'Du'},
            {'date_from': format_iso_date},
        )
        self.assertEqual(chips[0]['value'], '09/03/2024')

    def test_unknown_parameter_is_ignored(self):
        request = self.factory.get('/inspections/', {'page': '2', 'ordering': 'name'})
        self.assertEqual(build_filter_chips(request, {'branch': 'Branche'}), [])


class BuildSortStateTests(SimpleTestCase):
    """Tests de construction des en-têtes triables."""

    def setUp(self):
        self.factory = RequestFactory()
        self.columns = {'date': 'inspection_date', 'machine': 'machine__name'}

    def test_unsorted_column_links_to_ascending(self):
        request = self.factory.get('/inspections/')
        state = build_sort_state(request, self.columns, '')
        self.assertEqual(state['date']['aria_sort'], 'none')
        self.assertFalse(state['date']['active'])
        self.assertEqual(state['date']['url'], '?ordering=inspection_date')

    def test_ascending_column_links_to_descending(self):
        request = self.factory.get('/inspections/', {'ordering': 'inspection_date'})
        state = build_sort_state(request, self.columns, 'inspection_date')
        self.assertEqual(state['date']['aria_sort'], 'ascending')
        self.assertTrue(state['date']['active'])
        self.assertEqual(state['date']['url'], '?ordering=-inspection_date')

    def test_descending_column_links_to_ascending(self):
        request = self.factory.get('/inspections/', {'ordering': '-inspection_date'})
        state = build_sort_state(request, self.columns, '-inspection_date')
        self.assertEqual(state['date']['aria_sort'], 'descending')
        self.assertEqual(state['date']['url'], '?ordering=inspection_date')

    def test_sort_url_drops_page_and_keeps_filters(self):
        request = self.factory.get('/inspections/', {'branch': '4', 'page': '3'})
        state = build_sort_state(request, self.columns, '')
        self.assertEqual(state['date']['url'], '?branch=4&ordering=inspection_date')
