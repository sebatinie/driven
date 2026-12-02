"""One-command demo for Module 5 / Task 14.  Run:  python run_demo.py
Live server:  python manage.py migrate --run-syncdb && python manage.py seed_task14 && python manage.py runserver
"""
import logging
import os
from unittest import mock

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["TASK_DB"] = ":memory:"

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from django.test import Client  # noqa: E402

from task14app.models import User  # noqa: E402
from task14app.seed import seed  # noqa: E402

call_command("migrate", run_syncdb=True, verbosity=0)
ids = seed()
client = Client()
logging.getLogger("task14app").setLevel(logging.CRITICAL)  # hide the expected error log

checks = [
    ("ok", ids["ok"], 200),
    ("missing user", 9999, 404),
    ("invalid data (bad email)", ids["invalid_data"], 400),
    ("processing failed", ids["processing_failed"], 404),
]
for label, pk, want in checks:
    r = client.get(f"/users/{pk}/process/")
    print(f"{label:26} -> {r.status_code} {r.json()}")
    assert r.status_code == want

with mock.patch.object(User, "process_data", side_effect=RuntimeError("boom")):
    r = client.get(f"/users/{ids['ok']}/process/")
print(f"{'unexpected error':26} -> {r.status_code} {r.json()}")
assert r.status_code == 500
print("\nTask 14: all checks passed")
