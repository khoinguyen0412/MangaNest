from django.core.management.base import BaseCommand
from core.models import Country
import pycountry

class Command(BaseCommand):
    help = 'Seed all countries using pycountry'

    def handle(self, *args, **options):
        for country in pycountry.countries:
            Country.objects.get_or_create(name=country.name)
        self.stdout.write(self.style.SUCCESS('Successfully seeded all countries'))
