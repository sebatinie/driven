from django.core.management.base import BaseCommand

from task4app.seed import seed


class Command(BaseCommand):
    help = "Create demo users for task 4"

    def handle(self, *args, **options):
        ids = seed()
        self.stdout.write(self.style.SUCCESS(f"Seeded: {ids}"))
        for label, pk in ids.items():
            self.stdout.write(f"  http://127.0.0.1:8000/users/{pk}/overview/   ({label})")
