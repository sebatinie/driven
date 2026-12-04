"""
Module 9 - Q9: order_summaries(customer_id)

ONE annotated queryset (LEFT JOIN + SUM/GROUP BY done by the database):
  placed_on   = date of created_at
  item_count  = SUM(quantity)             -> 0 for orders without items (Coalesce)
  total       = SUM(price * quantity)     -> Decimal("0.00") for orders without items, 2 d.p.
Ordered by placed_on, then order id. No per-order queries.

Run:  python task9.py
"""
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import DecimalField, ExpressionWrapper, F, Sum, Value  # noqa: E402
from django.db.models.functions import Coalesce, TruncDate  # noqa: E402
from django.utils import timezone as dj_timezone  # noqa: E402

MONEY = DecimalField(max_digits=14, decimal_places=2)
CENTS = Decimal("0.01")


class Customer(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    created_at = models.DateTimeField(default=dj_timezone.now)

    class Meta:
        app_label = "shop"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()

    class Meta:
        app_label = "shop"


def order_summaries(customer_id):
    line_total = ExpressionWrapper(F("items__price") * F("items__quantity"), output_field=MONEY)

    queryset = (
        Order.objects.filter(customer_id=customer_id)
        .annotate(
            placed_on=TruncDate("created_at"),
            item_count=Coalesce(Sum("items__quantity"), 0),
            total=Coalesce(Sum(line_total), Value(Decimal("0.00")), output_field=MONEY),
        )
        .order_by("placed_on", "id")
    )

    rows = []
    for order in queryset:
        rows.append(
            {
                "order_id": order.id,
                "placed_on": order.placed_on,
                "item_count": order.item_count,
                # rounding to 2 d.p. here guards against DB-specific float noise (e.g. SQLite)
                "total": Decimal(order.total).quantize(CENTS, rounding=ROUND_HALF_UP),
            }
        )
    return rows


if __name__ == "__main__":
    from datetime import date

    create_tables(Customer, Order, OrderItem)
    ann, bob = Customer.objects.create(name="Ann"), Customer.objects.create(name="Bob")

    def at(month, day, hour=12):
        return datetime(2024, month, day, hour, 0, tzinfo=timezone.utc)

    later = Order.objects.create(customer=ann, created_at=at(3, 2))
    earlier_b = Order.objects.create(customer=ann, created_at=at(3, 1, 18))
    earlier_a = Order.objects.create(customer=ann, created_at=at(3, 1, 8))  # same day, lower id order below
    empty = Order.objects.create(customer=ann, created_at=at(3, 5))
    Order.objects.create(customer=bob, created_at=at(3, 1))

    OrderItem.objects.create(order=later, price=Decimal("10.10"), quantity=3)  # 30.30
    OrderItem.objects.create(order=later, price=Decimal("0.35"), quantity=2)  # 0.70 -> 31.00, 5 items
    OrderItem.objects.create(order=earlier_b, price=Decimal("2.50"), quantity=4)  # 10.00
    OrderItem.objects.create(order=earlier_a, price=Decimal("19.99"), quantity=1)  # 19.99
    # `empty` has no items

    with count_queries() as queries:
        result = order_summaries(ann.id)
    for row in result:
        print(row)
    assert len(queries) == 1, f"expected a single query, got {len(queries)}"
    assert [r["order_id"] for r in result] == [earlier_b.id, earlier_a.id, later.id, empty.id], \
        "ordered by placed_on, then order_id"
    assert result[0] == {"order_id": earlier_b.id, "placed_on": date(2024, 3, 1), "item_count": 4, "total": Decimal("10.00")}
    assert result[1]["total"] == Decimal("19.99") and result[1]["item_count"] == 1
    assert result[2] == {"order_id": later.id, "placed_on": date(2024, 3, 2), "item_count": 5, "total": Decimal("31.00")}
    assert result[3] == {"order_id": empty.id, "placed_on": date(2024, 3, 5), "item_count": 0, "total": Decimal("0.00")}
    assert order_summaries(9999) == []
    print("\nTask 9: all checks passed")
