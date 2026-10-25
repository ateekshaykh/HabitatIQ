from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.utils import timezone

from core.models import City, ComparisonHistory, UserQuery


def make_old_and_new():
    city = City.objects.create(name='Pune', state='Maharashtra', latitude=18.5, longitude=73.8)
    old = timezone.now() - timedelta(days=100)
    for _ in range(2):
        UserQuery.objects.filter(pk=UserQuery.objects.create(query='old', response={}).pk).update(timestamp=old)
        stale = ComparisonHistory.objects.create(result={})
        stale.cities.add(city)
        ComparisonHistory.objects.filter(pk=stale.pk).update(timestamp=old)
    UserQuery.objects.create(query='new', response={})
    ComparisonHistory.objects.create(result={}).cities.add(city)
    return city


@override_settings(DATA_RETENTION_DAYS=90)
class PurgeOldDataTests(TestCase):
    def test_deletes_only_data_older_than_the_retention_period(self):
        city = make_old_and_new()

        out = StringIO()
        call_command('purge_old_data', stdout=out)

        self.assertEqual(list(UserQuery.objects.values_list('query', flat=True)), ['new'])
        self.assertEqual(ComparisonHistory.objects.count(), 1)
        self.assertTrue(City.objects.filter(pk=city.pk).exists())
        self.assertIn('Deleted 2 chat messages and 2 comparisons', out.getvalue())

    def test_dry_run_deletes_nothing(self):
        make_old_and_new()

        out = StringIO()
        call_command('purge_old_data', '--dry-run', stdout=out)

        self.assertEqual(UserQuery.objects.count(), 3)
        self.assertEqual(ComparisonHistory.objects.count(), 3)
        self.assertIn('Would delete 2 chat messages and 2 comparisons', out.getvalue())

    def test_days_option_overrides_the_setting(self):
        make_old_and_new()

        call_command('purge_old_data', '--days', '200', stdout=StringIO())

        self.assertEqual(UserQuery.objects.count(), 3)

    def test_rejects_a_retention_period_below_one_day(self):
        with self.assertRaises(CommandError):
            call_command('purge_old_data', '--days', '0', stdout=StringIO())
