"""One-command demo for Module 7 / Q15.  Run:  python run_demo.py
Live server:  python manage.py migrate --run-syncdb && python manage.py seed_task15 && python manage.py runserver
"""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["TASK_DB"] = ":memory:"

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from rest_framework.test import APIClient  # noqa: E402

from task15app.seed import seed  # noqa: E402

call_command("migrate", run_syncdb=True, verbosity=0)
tokens = seed()
client = APIClient()

cases = [
    ("valid token", f"Bearer {tokens['good']}", 200, None),
    ("no header (None -> unauthenticated)", None, 401, None),
    ("other scheme (None -> unauthenticated)", "Basic abc", 401, None),
    ("'Bearer' without space (None)", "Bearer", 401, None),
    ("unknown token", "Bearer nope", 401, "Invalid token."),
    ("empty token", "Bearer ", 401, "Malformed Authorization header."),
    ("token with a space", "Bearer a b", 401, "Malformed Authorization header."),
    ("inactive user", f"Bearer {tokens['inactive']}", 401, "User inactive or deleted."),
]
for label, header, want_status, want_detail in cases:
    extra = {"HTTP_AUTHORIZATION": header} if header is not None else {}
    r = client.get("/whoami/", **extra)
    print(f"{label:42} -> {r.status_code} {r.json()}")
    assert r.status_code == want_status
    if want_detail:
        assert r.json()["detail"] == want_detail
print("\nQ15: all checks passed")
