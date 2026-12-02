"""One-command demo for Module 5 / Task 13.  Run:  python run_demo.py
Live server:  python manage.py migrate --run-syncdb && python manage.py seed_task13 && python manage.py runserver
"""
import logging
import os
from unittest import mock

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["TASK_DB"] = ":memory:"

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from django.db import OperationalError  # noqa: E402
from django.test import Client  # noqa: E402

from task13app.models import User  # noqa: E402

call_command("migrate", run_syncdb=True, verbosity=0)
user = User.objects.create(username="alice", email="alice@example.com")
client = Client()
logging.getLogger("task13app").setLevel(logging.CRITICAL)  # hide the expected error logs

r = client.get(f"/users/{user.pk}/")
print("existing user   ->", r.status_code, r.json())
assert r.status_code == 200 and r.json()["user"]["username"] == "alice"

r = client.get("/users/9999/")
print("missing user    ->", r.status_code, r.json())
assert r.status_code == 404

with mock.patch.object(User.objects, "get", side_effect=OperationalError("database is down")):
    r = client.get(f"/users/{user.pk}/")
print("database error  ->", r.status_code, r.json())
assert r.status_code == 500
print("\nTask 13: all checks passed")
