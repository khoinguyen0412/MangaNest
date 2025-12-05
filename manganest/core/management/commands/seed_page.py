from django.core.management.base import BaseCommand
from core.models import Chapter, Page
from django.core.files import File
import os

class Command(BaseCommand):
    help = "Seed each chapter with pages from local media folders"

    def handle(self, *args, **options):
        base_path = "media/manga_pages"
        count = 0

        for chapter in Chapter.objects.all():
            manga_title = chapter.manga.title.replace(" ", "_").lower()
            chapter_folder = os.path.join(base_path, manga_title, f"chapter_{chapter.number}")

            if not os.path.exists(chapter_folder):
                self.stdout.write(self.style.WARNING(f"No folder for {chapter}"))
                continue

            images = sorted(os.listdir(chapter_folder))
            for idx, image_name in enumerate(images, start=1):
                image_path = os.path.join(chapter_folder, image_name)
                if not os.path.isfile(image_path):
                    continue

                # Skip if already exists
                if Page.objects.filter(chapter=chapter, page_number=idx).exists():
                    continue

                with open(image_path, "rb") as img_file:
                    page = Page.objects.create(
                        chapter=chapter,
                        page_number=idx,
                    )
                    page.image.save(image_name, File(img_file), save=True)
                    count += 1

        self.stdout.write(self.style.SUCCESS(f"✅ Seeded {count} pages successfully."))
