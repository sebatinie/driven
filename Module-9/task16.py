"""
Module 9 - Q16: fix open_orders_for(customer_id)

Bugs in the original:
  1. filter(status="open" | status="pending") is a SyntaxError (and `|` cannot combine keyword
     arguments). Use status__in=("open", "pending")  (or Q(status="open") | Q(status="pending")).
  2. order_by("created_at") sorted OLDEST first; the question wants NEWEST first -> "-created_at".
Kept: exclude(total=0) for the zero-total rule. Still returns a (lazy) queryset, not a list.

Run:  python task16.py
"""
from datetime import datetime, timezone
from decimal import Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402


class Customer(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "shop"


def open_orders_for(customer_id):
    qs = Order.objects.filter(customer_id=customer_id)
    qs = qs.filter(status__in=("open", "pending"))
    qs = qs.exclude(total=0)
    return qs.order_by("-created_at", "-id")


if __name__ == "__main__":
    from django.db.models import QuerySet

    create_tables(Customer, Order)
    ann, bob = Customer.objects.create(name="Ann"), Customer.objects.create(name="Bob")

    def make(customer, status, total, day):
        order = Order.objects.create(customer=customer, status=status, total=Decimal(total))
        # auto_now_add ignores a value passed to create(), so set the timestamp afterwards
        Order.objects.filter(pk=order.pk).update(created_at=datetime(2024, 1, day, tzinfo=timezone.utc))
        return order

    older_open = make(ann, "open", "15.00", 1)
    newer_pending = make(ann, "pending", "8.00", 5)
    make(ann, "pending", "0", 6)  # total 0 -> excluded (the question's example)
    make(ann, "paid", "20.00", 7)  # not open
    make(ann, "cancelled", "3.00", 8)  # not open
    make(bob, "open", "1.00", 9)  # other customer

    result = open_orders_for(ann.id)
    assert isinstance(result, QuerySet), "must return a queryset"
    with count_queries() as queries:
        ids = [o.id for o in result]
    print("open order ids, newest first:", ids)
    assert ids == [newer_pending.id, older_open.id]
    assert len(queries) == 1

    assert [o.id for o in open_orders_for(ann.id).filter(status="open")] == [older_open.id]
    assert list(open_orders_for(9999)) == []
    print("\nTask 16: all checks passed")
