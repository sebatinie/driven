from django.core.management.base import BaseCommand

from task9app.seed import seed


class Command(BaseCommand):
    help = "Create demo products for task 9"

    def handle(self, *args, **options):
        ids = seed()
        self.stdout.write(self.style.SUCCESS(f"Seeded: {ids}"))
        self.stdout.write(f"  http://127.0.0.1:8000/products/{ids['in_stock']}/price/?discount=20")
