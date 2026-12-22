from django.core.management.base import BaseCommand
from django.utils import timezone
from journeys.models import RateWindow


class Command(BaseCommand):
    help = "Remove expired database-backed rate counters."

    def handle(self, *args, **options):
        count, _ = RateWindow.objects.filter(expires__lt=timezone.now()).delete()
        self.stdout.write(f"Removed {count} expired counters.")
