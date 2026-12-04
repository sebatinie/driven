"""
Module 9 - Q15: recent_paid_totals(customer_id, days)

{date: Decimal sum of total} for the customer's "paid" orders created in the last `days` days.
Grouping by calendar day (TruncDate) and summing are done by the database in ONE query; only days
with at least one matching order appear.

Run:  python task15.py
"""
from datetime import date, timedelta
from decimal import Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import Sum  # noqa: E402
from django.db.models.functions import TruncDate  # noqa: E402
from django.utils import timezone  # noqa: E402

CENTS = Decimal("0.01")


class User(models.Model):
    username = models.CharField(max_length=50)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        app_label = "shop"


def recent_paid_totals(customer_id, days):
    cutoff = timezone.now() - timedelta(days=days)
    rows = (
        Order.objects.filter(customer_id=customer_id, status="paid", created_at__gte=cutoff)
        .annotate(day=TruncDate("created_at"))
        .values("day")  # GROUP BY calendar date
        .annotate(day_total=Sum("total"))
        .order_by("day")
    )
    return {row["day"]: row["day_total"].quantize(CENTS) for row in rows}


if __name__ == "__main__":
    create_tables(User, Order)
    now = timezone.now().replace(hour=12, minute=0, second=0, microsecond=0)
    ann, bob = User.objects.create(username="ann"), User.objects.create(username="bob")

    def make(user, status, total, days_ago, hours=0):
        return Order.objects.create(
            customer=user, status=status, total=Decimal(total), created_at=now - timedelta(days=days_ago, hours=hours)
        )

    make(ann, "paid", "10.00", 1)
    make(ann, "paid", "5.25", 1, hours=2)  # same calendar day as the one above
    make(ann, "paid", "7.00", 3)
    make(ann, "pending", "50.00", 2)  # not paid
    make(ann, "paid", "100.00", 30)  # outside the window
    make(bob, "paid", "9.00", 1)  # other customer

    with count_queries() as queries:
        result = recent_paid_totals(ann.id, 7)
    print(result)
    assert len(queries) == 1
    assert result == {
        (now - timedelta(days=1)).date(): Decimal("15.25"),
        (now - timedelta(days=3)).date(): Decimal("7.00"),
    }
    assert all(isinstance(k, date) for k in result)
    assert (now - timedelta(days=2)).date() not in result, "days with no matching order must not appear"
    assert recent_paid_totals(9999, 7) == {}
    print("\nTask 15: all checks passed")
