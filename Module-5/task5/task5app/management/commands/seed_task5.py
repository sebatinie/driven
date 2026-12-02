from django.core.management.base import BaseCommand

from task5app.seed import seed


class Command(BaseCommand):
    help = "Create demo users for task 5"

    def handle(self, *args, **options):
        ids = seed()
        self.stdout.write(self.style.SUCCESS(f"Seeded: {ids}"))
        pk = ids["ok"]
        self.stdout.write(
            f"  curl -X POST http://127.0.0.1:8000/users/{pk}/settings/ "
            "-H 'Content-Type: application/json' -d '{\"theme\": \"dark\", \"language\": \"fr\"}'"
        )
