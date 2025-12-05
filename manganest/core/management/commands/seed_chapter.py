from django.core.management.base import BaseCommand
from core.models import Manga, Chapter

class Command(BaseCommand):
    help = 'Seed 3 chapters for each manga'

    def handle(self, *args, **options):
        mangas = Manga.objects.all()
        for manga in mangas:
            # Delete existing chapters if you want a clean seed
            Chapter.objects.filter(manga=manga).delete()
            
            for i in range(1, 4):
                Chapter.objects.create(
                    manga=manga,
                    number=i,
                    title=f"Random Chapter Name"
                )
            self.stdout.write(self.style.SUCCESS(f"✅ Created 3 chapters for '{manga.title}'"))
