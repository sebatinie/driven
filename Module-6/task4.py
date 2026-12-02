"""
Module 6 - Task 4 (multiple choice): answer is B

    async def receive(self, text_data):
        order = Order.objects.get(...)      # sync ORM call inside async code

Django's ORM is synchronous. Called from the event loop it raises
SynchronousOnlyOperation (and would block every other websocket if it didn't).
Wrap the query in sync_to_async (or use the native async API, e.g. aget()).

Requires Django.  Run:  python task4.py
"""
import asyncio
import os
import tempfile

try:
    import django
    from django.conf import settings
except ImportError:  # pragma: no cover
    raise SystemExit("Django is required for this demo: pip install -r requirements.txt")

db_file = os.path.join(tempfile.mkdtemp(), "demo.sqlite3")
settings.configure(
    DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": db_file}},
    INSTALLED_APPS=[],
    USE_TZ=True,
)
django.setup()

from asgiref.sync import sync_to_async  # noqa: E402
from django.core.exceptions import SynchronousOnlyOperation  # noqa: E402
from django.db import connection, models  # noqa: E402


class Order(models.Model):
    status = models.CharField(max_length=20)

    class Meta:
        app_label = "demo"


with connection.schema_editor() as editor:
    editor.create_model(Order)
Order.objects.create(id=7, status="shipped")


async def receive_bug(order_id):
    return Order.objects.get(id=order_id)  # what the reviewer flagged


async def receive_fixed_sync_to_async(order_id):
    return await sync_to_async(Order.objects.get)(id=order_id)  # answer B


async def receive_fixed_native_async(order_id):
    return await Order.objects.aget(id=order_id)  # Django 4.1+ native async ORM


async def main():
    try:
        await receive_bug(7)
    except SynchronousOnlyOperation as exc:
        print("bug            -> SynchronousOnlyOperation:", exc)
    else:
        raise AssertionError("expected SynchronousOnlyOperation")

    order = await receive_fixed_sync_to_async(7)
    print("sync_to_async  ->", order.status)
    assert order.status == "shipped"

    order = await receive_fixed_native_async(7)
    print("aget()         ->", order.status)
    assert order.status == "shipped"

    print(
        "\nAnswer: B\n"
        "A is wrong: ORM calls are allowed in async consumers if wrapped correctly.\n"
        "C is wrong: .get() returns a model instance (not awaitable); awaiting it fails.\n"
        "D is wrong: sync_to_async / database_sync_to_async already handle the thread for you."
    )
    print("\nTask 4: all checks passed")


if __name__ == "__main__":
    asyncio.run(main())
