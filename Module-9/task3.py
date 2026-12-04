"""
Module 9 - Q3: fix customer_orders(customer_id)

Bugs in the original:
  1. order_by("-created_at") sorted NEWEST first; the question wants created_at ASCENDING
     (id is added as a tie-breaker so equal timestamps stay deterministic).
  2. `"item_count": order.items.count()` ignored the annotation and ran one extra COUNT query PER
     ORDER (N+1). The annotated item_count is used instead -> one query in total.
  3. Instances were built just to copy three values; values() returns them directly.
Output example: {"id": 1, "total": "40.00", "item_count": 3}

Run:  python task3.py
"""
from datetime import datetime, timezone
from decimal import Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import Count  # noqa: E402
from django.utils import timezone as dj_timezone  # noqa: E402


class Customer(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(default=dj_timezone.now)

    class Meta:
        app_label = "shop"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(max_length=50)

    class Meta:
        app_label = "shop"


def customer_orders(customer_id):
    orders = (
        Order.objects.filter(customer_id=customer_id)
        .annotate(item_count=Count("items"))
        .order_by("created_at", "id")
        .values("id", "total", "item_count")
    )
    return [
        {"id": row["id"], "total": str(row["total"]), "item_count": row["item_count"]}
        for row in orders
    ]


if __name__ == "__main__":
    create_tables(Customer, Order, OrderItem)
    ann, bob = Customer.objects.create(name="Ann"), Customer.objects.create(name="Bob")

    first = Order.objects.create(customer=ann, total=Decimal("40.00"), created_at=datetime(2024, 1, 1, tzinfo=timezone.utc))
    second = Order.objects.create(customer=ann, total=Decimal("12.5"), created_at=datetime(2024, 2, 1, tzinfo=timezone.utc))
    Order.objects.create(customer=bob, total=Decimal("1.00"))
    for name in ("a", "b", "c"):
        OrderItem.objects.create(order=first, name=name)
    # `second` has no items -> item_count must be 0, not missing

    with count_queries() as queries:
        result = customer_orders(ann.id)
    print(result)
    assert result == [
        {"id": first.id, "total": "40.00", "item_count": 3},
        {"id": second.id, "total": "12.50", "item_count": 0},
    ]
    assert len(queries) == 1, f"expected 1 query (no N+1), got {len(queries)}"
    assert customer_orders(9999) == []
    print("\nTask 3: all checks passed")
