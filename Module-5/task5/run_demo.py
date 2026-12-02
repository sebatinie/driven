"""One-command demo for Module 5 / Task 5.  Run:  python run_demo.py

Shows 404s, 400s, success, rollback after a handled error, and rollback +
Django's default 500 for an unexpected error.  In-memory DB; nothing on disk.
Live server:  python manage.py migrate --run-syncdb && python manage.py seed_task5 && python manage.py runserver
"""
import json
import logging
import os
from unittest import mock

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["TASK_DB"] = ":memory:"

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from django.test import Client  # noqa: E402

from task5app.models import Profile, Settings  # noqa: E402
from task5app.seed import seed  # noqa: E402

call_command("migrate", run_syncdb=True, verbosity=0)
ids = seed()
client = Client(raise_request_exception=False)
logging.getLogger("django.request").setLevel(logging.CRITICAL)  # hide the expected 500 traceback
logging.getLogger("task5app").setLevel(logging.WARNING)


def post(pk, data):
    r = client.post(f"/users/{pk}/settings/", json.dumps(data), content_type="application/json")
    body = r.json() if r["Content-Type"].startswith("application/json") else "<default Django 500 page>"
    return r.status_code, body


def count():
    return Profile.objects.get(user_id=ids["ok"]).settings_update_count


checks = [
    ("success", ids["ok"], {"theme": "dark", "language": "fr"}, 200),
    ("missing user", 9999, {}, 404),
    ("missing profile", ids["no_profile"], {}, 404),
    ("missing settings", ids["no_settings"], {}, 404),
    ("blank profile name", ids["blank_name"], {}, 400),
]
for label, pk, data, want in checks:
    status, body = post(pk, data)
    print(f"{label:20} -> {status} {body}")
    assert status == want

before = count()
status, body = post(ids["ok"], {"theme": "neon"})
print(f"{'invalid theme':20} -> {status} {body}")
assert status == 400 and count() == before, "handled error must roll back the counter"
print(f"  counter before={before} after={count()}  (rolled back)")

with mock.patch.object(Settings, "save", side_effect=RuntimeError("disk exploded")):
    status, body = post(ids["ok"], {"theme": "light"})
print(f"{'unexpected error':20} -> {status} {body}")
assert status == 500 and count() == before
print(f"  counter before={before} after={count()}  (rolled back, error fell through to Django)")
print("\nTask 5: all checks passed")
