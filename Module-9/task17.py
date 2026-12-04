"""
Module 9 - Q17: recent_order_totals(customer_id)

Latest 20 "paid" orders of a customer as {"order_id", "total_with_tax"}, newest first.
total_with_tax = order.total * region.tax_rate is computed IN the query (annotation across the
region foreign key -> one JOIN), so there is no per-order Region lookup. Result rows are fetched
with values() in a single query, then rounded to 2 decimal places (ROUND_HALF_UP).

Assumes every order has a region (non-null FK), as in the question.

Run:  python task17.py
"""
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import DecimalField, ExpressionWrapper, F  # noqa: E402

CENTS = Decimal("0.01")


class Region(models.Model):
    name = models.CharField(max_length=50)
    tax_rate = models.DecimalField(max_digits=6, decimal_places=4)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer_id = models.IntegerField()
    status = models.CharField(max_length=20)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField()
    region = models.ForeignKey(Region, on_delete=models.CASCADE)

    class Meta:
        app_label = "shop"


def recent_order_totals(customer_id):
    queryset = (
        Order.objects.filter(customer_id=customer_id, status="paid")
        .annotate(
            total_with_tax=ExpressionWrapper(
                F("total") * F("region__tax_rate"),
                output_field=DecimalField(max_digits=14, decimal_places=4),
            )
        )
        .order_by("-created_at", "-id")
        .values("id", "total_with_tax")[:20]
    )

    rows = []
    for row in queryset:  # one query; each row already carries its tax-adjusted total
        rows.append(
            {
                "order_id": row["id"],
                "total_with_tax": Decimal(row["total_with_tax"]).quantize(CENTS, rounding=ROUND_HALF_UP),
            }
        )
    return rows


if __name__ == "__main__":
    create_tables(Region, Order)
    standard = Region.objects.create(name="Standard", tax_rate=Decimal("1.0825"))
    reduced = Region.objects.create(name="Reduced", tax_rate=Decimal("1.0500"))
    base = datetime(2024, 1, 1, tzinfo=timezone.utc)

    orders = []
    for i in range(25):  # 25 paid orders, oldest first
        region = standard if i % 2 == 0 else reduced
        orders.append(
            Order.objects.create(customer_id=1, status="paid", total=Decimal("100.00"), created_at=base + timedelta(days=i), region=region)
        )
    Order.objects.create(customer_id=1, status="pending", total=Decimal("5.00"), created_at=base + timedelta(days=99), region=standard)
    Order.objects.create(customer_id=2, status="paid", total=Decimal("5.00"), created_at=base + timedelta(days=99), region=standard)

    with count_queries() as queries:
        result = recent_order_totals(1)
    print(result[:3], "...")
    assert len(queries) == 1, f"expected a single query, got {len(queries)}"
    assert len(result) == 20, "only the first 20 orders"
    assert result[0] == {"order_id": orders[24].id, "total_with_tax": Decimal("108.25")}  # i=24 -> standard
    assert result[1] == {"order_id": orders[23].id, "total_with_tax": Decimal("105.00")}  # i=23 -> reduced
    assert [r["order_id"] for r in result] == [o.id for o in reversed(orders[5:])], "newest first"
    assert recent_order_totals(3) == []
    print("\nTask 17: all checks passed")
