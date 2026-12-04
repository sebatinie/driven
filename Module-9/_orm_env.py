"""Shared helpers for the Module 9 tasks (not a task itself).

Every taskN.py is runnable on its own: it configures Django with an in-memory SQLite database,
defines the models the question assumes (under the app label "shop"), creates the tables, and then
exercises the function with assertions - including how many SQL queries it ran.

When you copy a solution into a real project, delete the `setup()` call and the model classes and
import your real `shop.models` instead.
"""
import django
from django.conf import settings


def setup():
    if not settings.configured:
        settings.configure(
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
            INSTALLED_APPS=[],
            USE_TZ=True,
            TIME_ZONE="UTC",
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
            SECRET_KEY="demo-only",
        )
        django.setup()


def create_tables(*models):
    """Create the tables for the given models (in the order given)."""
    from django.db import connection

    with connection.schema_editor() as editor:
        for model in models:
            editor.create_model(model)


def count_queries():
    """Use as:  with count_queries() as q: ...;  len(q) is the number of SQL queries executed."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    return CaptureQueriesContext(connection)
