from django.core.management.base import BaseCommand

from task13app.models import User


class Command(BaseCommand):
    help = "Create a demo user for task 13"

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(username="alice", defaults={"email": "alice@example.com"})
        self.stdout.write(self.style.SUCCESS(f"Seeded user id={user.pk}: http://127.0.0.1:8000/users/{user.pk}/"))
