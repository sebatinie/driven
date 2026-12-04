"""
Module 9 - Q1: order_totals(customer_id)

List of {"order_id", "status", "total"} for ONE customer's "paid"/"shipped" orders, sorted by id.
One query, built with values() (no model instances), and `total` stays a Decimal.

Run:  python task1.py      (needs Django: pip install -r requirements.txt)
"""
from decimal import Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import F  # noqa: E402


class Customer(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        app_label = "shop"


def order_totals(customer_id):
    return list(
        Order.objects.filter(customer_id=customer_id, status__in=["paid", "shipped"])
        .annotate(order_id=F("id"))
        .order_by("id")
        .values("order_id", "status", "total")
    )


if __name__ == "__main__":
    create_tables(Customer, Order)
    ann, bob = Customer.objects.create(name="Ann"), Customer.objects.create(name="Bob")
    o1 = Order.objects.create(customer=ann, status="paid", total=Decimal("10.50"))
    Order.objects.create(customer=ann, status="pending", total=Decimal("99.00"))  # wrong status
    o3 = Order.objects.create(customer=ann, status="shipped", total=Decimal("20.00"))
    Order.objects.create(customer=ann, status="cancelled", total=Decimal("5.00"))  # wrong status
    Order.objects.create(customer=bob, status="paid", total=Decimal("7.00"))  # other customer

    with count_queries() as queries:
        result = order_totals(ann.id)
    print(result)
    assert len(queries) == 1, f"expected a single query, got {len(queries)}"
    assert result == [
        {"order_id": o1.id, "status": "paid", "total": Decimal("10.50")},
        {"order_id": o3.id, "status": "shipped", "total": Decimal("20.00")},
    ]
    assert all(isinstance(row["total"], Decimal) for row in result)
    assert order_totals(9999) == []
    print("SQL:", queries[0]["sql"])
    print("\nTask 1: all checks passed")
