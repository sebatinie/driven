"""
Module 9 - Q2: fix active_customers_2024(Customer)

Bugs in the original:
  1. The conditional count filtered on year 2023 - the question is about 2024.
     (With the 2023 filter, the example customer would get order_count 1 instead of 3.)
  2. The queryset was evaluated into model instances and copied into dicts by a Python loop;
     values() returns the dicts straight from the database.
Kept: the conditional Count (so a customer's 2023 orders are not counted) and the HAVING-style
filter order_count > 0 that drops customers with no 2024 orders. The signature still takes the
model class, as in the original.

Run:  python task2.py
"""
from datetime import datetime, timezone

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import Count, Q  # noqa: E402


class Customer(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    placed_at = models.DateTimeField()

    class Meta:
        app_label = "shop"


def active_customers_2024(Customer):
    qs = (
        Customer.objects.annotate(
            order_count=Count("orders", filter=Q(orders__placed_at__year=2024))
        )
        .filter(order_count__gt=0)
        .order_by("name")
        .values("name", "order_count")
    )
    return list(qs)


if __name__ == "__main__":
    create_tables(Customer, Order)

    def at(year, month=6, day=1):
        return datetime(year, month, day, 12, 0, tzinfo=timezone.utc)

    zed = Customer.objects.create(name="Zed")
    amy = Customer.objects.create(name="Amy")
    old = Customer.objects.create(name="OnlyOld")
    Customer.objects.create(name="NoOrders")
    for when in (at(2024, 1, 5), at(2024, 6, 1), at(2024, 12, 31), at(2023, 12, 31)):
        Order.objects.create(customer=zed, placed_at=when)  # three 2024 orders + one 2023 order
    Order.objects.create(customer=amy, placed_at=at(2024, 2, 2))
    Order.objects.create(customer=old, placed_at=at(2023, 5, 5))
    Order.objects.create(customer=old, placed_at=at(2025, 1, 1))

    with count_queries() as queries:
        result = active_customers_2024(Customer)
    print(result)
    assert result == [{"name": "Amy", "order_count": 1}, {"name": "Zed", "order_count": 3}]
    assert len(queries) == 1
    print("\nTask 2: all checks passed")
