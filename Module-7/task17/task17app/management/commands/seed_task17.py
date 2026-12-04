from django.core.management.base import BaseCommand

from task17app.seed import seed


class Command(BaseCommand):
    help = "Create demo users and API tokens for task17"

    def handle(self, *args, **options):
        tokens = seed()
        self.stdout.write(self.style.SUCCESS(f"Seeded tokens: {tokens}"))
        self.stdout.write(f"  curl -H 'Authorization: Bearer {tokens['good']}' http://127.0.0.1:8000/whoami/")
