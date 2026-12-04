"""
Module 9 - Q13: fix paid_totals() and paid_totals_filtered()

Bugs in the original:
  paid_totals():
    Sum(..., filter=Q(status='paid')) returns NULL/None for a customer with no paid orders, but the
    question wants 0. Wrap in Coalesce(..., 0).
  paid_totals_filtered():
    filter(orders__status='paid') BEFORE annotate removes every customer that has no paid order
    (they vanish instead of mapping to 0), and it joins/filters the orders row set for the whole
    query. The conditional aggregate (filter= inside Sum) is the right tool, so this function is
    now just the same single query.
Both run ONE query. (Customer names are used as keys, as required; duplicate names would collide.)

Run:  python task13.py
"""
from decimal import Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import DecimalField, Q, Sum, Value  # noqa: E402
from django.db.models.functions import Coalesce  # noqa: E402

MONEY = DecimalField(max_digits=12, decimal_places=2)


class Customer(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        app_label = "shop"


def paid_totals():
    rows = Customer.objects.annotate(
        paid_total=Coalesce(
            Sum("orders__amount", filter=Q(orders__status="paid")),
            Value(Decimal("0.00")),
            output_field=MONEY,
        )
    ).values_list("name", "paid_total")
    return {name: total for name, total in rows}


def paid_totals_filtered():
    """Same result as paid_totals(); kept under its old name. See the module docstring."""
    return paid_totals()


if __name__ == "__main__":
    create_tables(Customer, Order)
    ann, bob, cy = (Customer.objects.create(name=n) for n in ("Ann", "Bob", "Cy"))
    Order.objects.create(customer=ann, status="paid", amount=Decimal("10"))
    Order.objects.create(customer=ann, status="paid", amount=Decimal("5"))
    Order.objects.create(customer=ann, status="pending", amount=Decimal("7"))  # not counted
    Order.objects.create(customer=bob, status="pending", amount=Decimal("99"))  # only unpaid -> 0
    # Cy has no orders at all -> 0

    for fn in (paid_totals, paid_totals_filtered):
        with count_queries() as queries:
            result = fn()
        print(f"{fn.__name__}: {result}")
        assert len(queries) == 1
        assert result == {"Ann": 15, "Bob": 0, "Cy": 0}  # the question's example: 10 + 5, unpaid 7 ignored
        assert all(isinstance(v, Decimal) for v in result.values())
    print("\nTask 13: all checks passed")
