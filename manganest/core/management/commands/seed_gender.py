from django.core.management.base import BaseCommand
from core.models import Gender

class Command(BaseCommand):
    help = 'Seed the database with default genders (Male, Female, Other)'

    def handle(self, *args, **options):
        genders = ['Male', 'Female', 'Other']
        for g in genders:
            obj, created = Gender.objects.get_or_create(name=g)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Added gender: {g}'))
            else:
                self.stdout.write(self.style.WARNING(f'Gender "{g}" already exists'))
