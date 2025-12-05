from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Seed a default admin user'

    def handle(self, *args, **kwargs):
        # Change these credentials as needed
        username = 'admin'
        email = 'admin@example.com'
        password = 'admin1234'

        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(self.style.SUCCESS(f'Admin user "{username}" created successfully!'))
        else:
            self.stdout.write(self.style.WARNING(f'Admin user "{username}" already exists.'))
