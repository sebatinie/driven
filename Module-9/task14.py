"""
Module 9 - Q14: order_totals(user_id)  - paid totals grouped by year, in one query

SELECT year, SUM(total), COUNT(id) ... WHERE user = X AND status = 'paid' GROUP BY year ORDER BY year
Years without paid orders simply have no rows, so they never appear.

Run:  python task14.py
"""
from datetime import datetime, timezone
from decimal import Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import Count, Sum  # noqa: E402
from django.db.models.functions import ExtractYear  # noqa: E402
from django.utils import timezone as dj_timezone  # noqa: E402

CENTS = Decimal("0.01")


class User(models.Model):
    username = models.CharField(max_length=50)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(default=dj_timezone.now)

    class Meta:
        app_label = "shop"


def order_totals(user_id):
    rows = (
        Order.objects.filter(user_id=user_id, status="paid")
        .annotate(year=ExtractYear("created_at"))
        .values("year")  # GROUP BY year
        .annotate(total_paid=Sum("total"), order_count=Count("id"))
        .order_by("year")
    )
    # One database query; the comprehension only formats the already-grouped rows (cents, not sums).
    return [
        {
            "year": row["year"],
            "total_paid": row["total_paid"].quantize(CENTS),
            "order_count": row["order_count"],
        }
        for row in rows
    ]


if __name__ == "__main__":
    create_tables(User, Order)
    ann, bob = User.objects.create(username="ann"), User.objects.create(username="bob")

    def at(year, month=6):
        return datetime(year, month, 15, 12, 0, tzinfo=timezone.utc)

    Order.objects.create(user=ann, status="paid", total=Decimal("10.00"), created_at=at(2023))
    Order.objects.create(user=ann, status="paid", total=Decimal("5.50"), created_at=at(2023, 11))
    Order.objects.create(user=ann, status="paid", total=Decimal("20.00"), created_at=at(2024))
    Order.objects.create(user=ann, status="pending", total=Decimal("99.00"), created_at=at(2022))  # not paid
    Order.objects.create(user=bob, status="paid", total=Decimal("1.00"), created_at=at(2023))  # other user

    with count_queries() as queries:
        result = order_totals(ann.id)
    print(result)
    assert len(queries) == 1
    assert result == [
        {"year": 2023, "total_paid": Decimal("15.50"), "order_count": 2},
        {"year": 2024, "total_paid": Decimal("20.00"), "order_count": 1},
    ]
    assert order_totals(9999) == []
    print("\nTask 14: all checks passed")
