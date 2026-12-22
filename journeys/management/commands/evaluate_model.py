import json
from django.core.management.base import BaseCommand
from journeys.recommendations import evaluate


class Command(BaseCommand):
    help = "Evaluate the synthetic preference model against a deterministic holdout."

    def handle(self, *args, **options):
        self.stdout.write(json.dumps(evaluate(), indent=2))
