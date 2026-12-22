from django.conf import settings
from django.core.management.base import BaseCommand
from django.test import RequestFactory
from journeys.views import seo_file


class Command(BaseCommand):
    help = 'Regenerate checked-in public SEO documents using the runtime responses.'

    def handle(self, *args, **options):
        for filename in ('robots.txt', 'sitemap.xml', 'llms.txt', 'llms-full.txt'):
            response = seo_file(RequestFactory().get('/' + filename), filename)
            (settings.BASE_DIR / filename).write_bytes(response.content)
            self.stdout.write(filename)
