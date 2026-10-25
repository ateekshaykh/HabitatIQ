from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from core.models import ComparisonHistory, UserQuery


class Command(BaseCommand):
    help = "Delete saved chat messages and comparisons older than the retention period (DATA_RETENTION_DAYS, default 90)."

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=None, help="Keep this many days of data (overrides DATA_RETENTION_DAYS).")
        parser.add_argument('--dry-run', action='store_true', help="Only report what would be deleted.")

    def handle(self, *args, **options):
        days = options['days'] if options['days'] is not None else settings.DATA_RETENTION_DAYS
        if days < 1:
            raise CommandError("The retention period must be at least 1 day.")

        cutoff = timezone.now() - timedelta(days=days)
        queries = UserQuery.objects.filter(timestamp__lt=cutoff)
        comparisons = ComparisonHistory.objects.filter(timestamp__lt=cutoff)

        if options['dry_run']:
            self.stdout.write(f"Would delete {queries.count()} chat messages and {comparisons.count()} comparisons older than {days} days.")
            return

        queries_deleted, _ = queries.delete()
        # Deleting a comparison also removes its rows in the cities join table; the cities themselves stay.
        comparisons_deleted = comparisons.count()
        comparisons.delete()
        self.stdout.write(f"Deleted {queries_deleted} chat messages and {comparisons_deleted} comparisons older than {days} days.")
