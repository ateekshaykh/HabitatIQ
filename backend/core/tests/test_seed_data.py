from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from core.models import City, LivabilityMetrics


class SeedCommandTests(TestCase):
    def run_seed(self, *args):
        output = StringIO()
        call_command('seed_data', *args, stdout=output)
        return output.getvalue()

    def test_running_it_again_keeps_cities_and_their_metrics(self):
        self.run_seed()
        pune = City.objects.get(name='Pune')
        LivabilityMetrics.objects.create(
            city=pune, aqi=77, avg_temperature=22.0, population_density=12807,
            literacy_rate=91.5, crime_rate=280, livability_score=70,
        )

        output = self.run_seed()

        self.assertEqual(City.objects.count(), 47)
        self.assertEqual(City.objects.get(name='Pune').id, pune.id)
        self.assertEqual(LivabilityMetrics.objects.get(city=pune).aqi, 77)
        self.assertIn('0 cities added, 47 already there', output)

    def test_it_adds_only_the_missing_cities(self):
        self.run_seed()
        City.objects.filter(name='Jammu').delete()

        output = self.run_seed()

        self.assertEqual(City.objects.count(), 47)
        self.assertIn('1 cities added', output)

    def test_reset_wipes_everything_first(self):
        self.run_seed()
        pune = City.objects.get(name='Pune')
        LivabilityMetrics.objects.create(
            city=pune, aqi=77, avg_temperature=22.0, population_density=12807,
            literacy_rate=91.5, crime_rate=280, livability_score=70,
        )

        self.run_seed('--reset')

        self.assertEqual(City.objects.count(), 47)
        self.assertEqual(LivabilityMetrics.objects.count(), 0)

    def test_it_corrects_the_coordinates_of_an_existing_city_without_replacing_it(self):
        self.run_seed()
        pune = City.objects.get(name='Pune')
        City.objects.filter(pk=pune.pk).update(latitude=0.0, longitude=0.0)

        output = self.run_seed()

        pune.refresh_from_db()
        self.assertEqual((pune.latitude, pune.longitude), (18.5204, 73.8567))
        self.assertEqual(City.objects.get(name='Pune').id, pune.id)
        self.assertIn('0 cities added', output)

    def test_it_runs_in_a_constant_number_of_queries(self):
        with self.assertNumQueries(2):  # read what exists, then create the 47 cities in one batch
            self.run_seed()
        with self.assertNumQueries(1):  # nothing missing and nothing moved: just the read
            self.run_seed()
