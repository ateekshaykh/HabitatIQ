from datetime import timedelta
from unittest.mock import patch

from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from core.models import City, LivabilityMetrics
from services import data_service
from services.external_api_service import DEMOGRAPHIC_DATA, get_demographic_data

HELD_CITIES = {'bathinda', 'jammu', 'jamshedpur', 'mangalore', 'prayagraj', 'raipur', 'siliguri'}


class DemographicDataTests(SimpleTestCase):
    def test_every_entry_has_the_four_fields(self):
        for city, data in DEMOGRAPHIC_DATA.items():
            with self.subTest(city=city):
                self.assertEqual(set(data), {'population', 'population_density', 'literacy_rate', 'crime_rate'})

    def test_keys_are_clean_lowercase_names(self):
        for city in DEMOGRAPHIC_DATA:
            self.assertEqual(city, city.strip().lower())

    def test_cities_without_a_verified_area_have_no_population(self):
        for city, data in DEMOGRAPHIC_DATA.items():
            with self.subTest(city=city):
                if city in HELD_CITIES:
                    self.assertIsNone(data['population'])
                else:
                    self.assertGreater(data['population'], 100_000)

    def test_density_is_plausible_for_the_population(self):
        """Population over density is the area, so it must be a real city-sized area, not a district's."""
        for city, data in DEMOGRAPHIC_DATA.items():
            if data['population'] is None:
                continue
            area = data['population'] / data['population_density']
            with self.subTest(city=city, area=round(area, 1)):
                # Municipal areas in this list run from about 60 km2 (Vijayawada) to 1,484 km2 (the Delhi territory).
                self.assertGreater(area, 55)
                self.assertLess(area, 1500)

    def test_known_cities_use_their_municipal_figures(self):
        self.assertEqual(get_demographic_data('Pune')['population'], 3124458)
        self.assertEqual(get_demographic_data('Pune')['population_density'], 12807)
        self.assertEqual(get_demographic_data('Mumbai')['population_density'], 20620)
        self.assertEqual(get_demographic_data(' Mumbai ')['population'], 12442373)


class PopulationFlowTests(TestCase):
    def setUp(self):
        cache.clear()

    def make_city(self, name):
        return City.objects.create(name=name, state='Test State', latitude=1.0, longitude=1.0)

    @patch('services.data_service.fetch_live_weather_and_aqi', return_value={'aqi': 60, 'avg_temperature': 25.0})
    def test_first_request_stores_population_and_density(self, _live):
        self.make_city('Pune')

        city = data_service.get_city('Pune')

        self.assertEqual(city['metrics']['population'], 3124458)
        self.assertEqual(city['metrics']['population_density'], 12807)
        self.assertEqual(LivabilityMetrics.objects.get(city__name='Pune').population, 3124458)

    @patch('services.data_service.fetch_live_weather_and_aqi', return_value={'aqi': 60, 'avg_temperature': 25.0})
    def test_a_held_city_has_no_population_but_keeps_its_density(self, _live):
        self.make_city('Jammu')

        city = data_service.get_city('Jammu')

        self.assertIsNone(city['metrics']['population'])
        self.assertEqual(city['metrics']['population_density'], 3500)

    def make_saved_metrics(self, city, weather_updated_at, **overrides):
        """A metrics row as an earlier deploy left it: old demographic figures, weather fetched when given."""
        values = dict(aqi=60, avg_temperature=25.0, population=3124458, population_density=12807,
                      literacy_rate=91.5, crime_rate=280, livability_score=1, weather_updated_at=weather_updated_at)
        values.update(overrides)
        return LivabilityMetrics.objects.create(city=city, **values)

    def test_a_saved_row_picks_up_corrected_demographics_and_rescores(self):
        city = self.make_city('Pune')
        self.make_saved_metrics(city, timezone.now())

        result = data_service.get_city('Pune')

        saved = LivabilityMetrics.objects.get(city=city)
        self.assertEqual(saved.literacy_rate, DEMOGRAPHIC_DATA['pune']['literacy_rate'])
        self.assertEqual(result['metrics']['literacy_rate'], DEMOGRAPHIC_DATA['pune']['literacy_rate'])
        self.assertGreater(saved.livability_score, 1)

    @patch('services.data_service.fetch_live_weather_and_aqi', return_value={'aqi': 70, 'avg_temperature': 26.0})
    def test_the_sync_also_runs_when_the_weather_is_stale(self, _live):
        city = self.make_city('Pune')
        self.make_saved_metrics(city, timezone.now() - timedelta(hours=5))

        data_service.get_city('Pune')

        saved = LivabilityMetrics.objects.get(city=city)
        self.assertEqual(saved.literacy_rate, DEMOGRAPHIC_DATA['pune']['literacy_rate'])
        self.assertEqual(saved.aqi, 70)

    def test_a_held_city_loses_a_population_that_the_data_no_longer_has(self):
        city = self.make_city('Jammu')
        self.make_saved_metrics(city, timezone.now(), population=502197, population_density=3500,
                                literacy_rate=DEMOGRAPHIC_DATA['jammu']['literacy_rate'], crime_rate=234)

        data_service.get_city('Jammu')

        self.assertIsNone(LivabilityMetrics.objects.get(city=city).population)

    def test_a_city_outside_the_dataset_keeps_its_values(self):
        city = self.make_city('Nowhereville')
        self.make_saved_metrics(city, timezone.now(), population=None, literacy_rate=70.0)

        data_service.get_city('Nowhereville')

        saved = LivabilityMetrics.objects.get(city=city)
        self.assertEqual(saved.literacy_rate, 70.0)
        self.assertEqual(saved.livability_score, 1)

    @patch('services.data_service.fetch_live_data_for_locations', return_value=[{'aqi': 60, 'avg_temperature': 25.0}] * 2)
    def test_the_comparison_data_carries_population_too(self, _live):
        self.make_city('Pune')
        self.make_city('Jammu')

        cities = {c['name']: c for c in data_service.get_comparison_data(['Pune', 'Jammu'])}

        self.assertEqual(cities['Pune']['metrics']['population'], 3124458)
        self.assertIsNone(cities['Jammu']['metrics']['population'])
