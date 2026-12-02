"""One-command demo for Module 5 / Task 9.  Run:  python run_demo.py
Live server:  python manage.py migrate --run-syncdb && python manage.py seed_task9 && python manage.py runserver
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

from task9app.seed import seed  # noqa: E402

call_command("migrate", run_syncdb=True, verbosity=0)
ids = seed()
client = Client()
logging.getLogger("task9app").setLevel(logging.CRITICAL)  # hide the expected logged traceback

cases = [
    (f"/products/{ids['in_stock']}/price/?discount=20", 200, "Price: 800.00"),
    (f"/products/{ids['in_stock']}/price/", 200, "Price: 1000.00"),
    (f"/products/{ids['in_stock']}/price/25/", 200, "Price: 750.00"),
    ("/products/9999/price/", 404, "Product not found"),
    (f"/products/{ids['in_stock']}/price/?discount=150", 400, "Invalid discount value"),
    (f"/products/{ids['in_stock']}/price/?discount=abc", 400, "Invalid discount value"),
    (f"/products/{ids['out_of_stock']}/price/", 503, "Product out of stock"),
]
for url, status, body in cases:
    r = client.get(url)
    print(f"GET {url:42} -> {r.status_code} {r.content.decode()}")
    assert (r.status_code, r.content.decode()) == (status, body)

with mock.patch("task9app.views._load_product", side_effect=RuntimeError("boom")):
    r = client.get(f"/products/{ids['in_stock']}/price/")
print(f"{'GET (simulated crash)':46} -> {r.status_code} {r.content.decode()}")
assert (r.status_code, r.content.decode()) == (500, "Server error")
print("\nTask 9: all checks passed")
