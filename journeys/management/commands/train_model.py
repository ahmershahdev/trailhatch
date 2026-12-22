import json
from pathlib import Path
from django.core.management.base import BaseCommand
from journeys import recommendations


class Command(BaseCommand):
    help = 'Fit and publish the deterministic synthetic preference model artifact.'

    def handle(self, *args, **options):
        artifact = {
            'version': 'synthetic-logistic-v1',
            'features': ['bias', 'interest_match', 'affordability', 'manageable_duration', 'mobility_compatible'],
            'training_seed': 42,
            'training_examples': 1400,
            'weights': recommendations.train(),
            'holdout_seed': 71,
            'metrics': recommendations.evaluate(),
        }
        path = Path(recommendations.__file__).with_name('preference-model.json')
        temporary = path.with_suffix('.tmp')
        temporary.write_text(json.dumps(artifact, indent=2) + '\n', encoding='utf-8')
        temporary.replace(path)
        self.stdout.write(str(path))
