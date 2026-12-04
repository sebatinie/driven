"""One-command demo for Module 7 / Q17.  Run:  python run_demo.py
Live server:  python manage.py migrate --run-syncdb && python manage.py seed_task17 && python manage.py runserver
"""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["TASK_DB"] = ":memory:"

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402
from rest_framework.test import APIClient  # noqa: E402

from task17app.seed import seed  # noqa: E402

call_command("migrate", run_syncdb=True, verbosity=0)
tokens = seed()
client = APIClient()

cases = [
    ("Bearer prefix", f"Bearer {tokens['good']}", 200, None),
    ("legacy Token prefix", f"Token {tokens['good']}", 200, None),
    ("no header (None)", None, 401, None),
    ("unsupported keyword (None)", "Basic abc", 401, None),
    ("unknown token", "Token nope", 401, "Invalid token"),
    ("inactive user", f"Bearer {tokens['inactive']}", 401, "User is inactive"),
]
for label, header, want_status, want_detail in cases:
    extra = {"HTTP_AUTHORIZATION": header} if header is not None else {}
    r = client.get("/whoami/", **extra)
    print(f"{label:28} -> {r.status_code} {r.json()}")
    assert r.status_code == want_status
    if want_detail:
        assert r.json()["detail"] == want_detail
print("\nQ17: all checks passed")
