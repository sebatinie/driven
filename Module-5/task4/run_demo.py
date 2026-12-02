"""One-command demo for Module 5 / Task 4.  Run:  python run_demo.py

Uses an in-memory SQLite DB, so nothing is written to disk.
For a live server instead:
    python manage.py migrate --run-syncdb
    python manage.py seed_task4
    python manage.py runserver
"""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["TASK_DB"] = ":memory:"

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from django.test import Client  # noqa: E402

from task4app.seed import seed  # noqa: E402

call_command("migrate", run_syncdb=True, verbosity=0)
ids = seed()
client = Client()

expected = {"complete": 200, "no_profile": 404, "no_settings": 404}
for label, pk in ids.items():
    response = client.get(f"/users/{pk}/overview/")
    print(f"{label:12} GET /users/{pk}/overview/ -> {response.status_code} {response.json()}")
    assert response.status_code == expected[label]

response = client.get("/users/9999/overview/")
print(f"{'no_user':12} GET /users/9999/overview/ -> {response.status_code} {response.json()}")
assert response.status_code == 404
print("\nTask 4: all checks passed")
