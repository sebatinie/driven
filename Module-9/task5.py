"""
Module 9 - Q5: get_recent_paid_orders(customer_id, days)

Returns an UNEVALUATED queryset: customer + status "paid" + created within the last `days` days,
newest first, with `items` prefetched (iterating order.items.all() costs no extra queries).
Total cost when iterated: 2 queries (orders, then one IN-query for all the items) - not 1 + N.

Run:  python task5.py
"""
from datetime import timedelta

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.utils import timezone  # noqa: E402


class Customer(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        app_label = "shop"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(max_length=50)

    class Meta:
        app_label = "shop"


def get_recent_paid_orders(customer_id, days):
    cutoff = timezone.now() - timedelta(days=days)

    queryset = Order.objects.filter(
        customer_id=customer_id,
        status="paid",
        created_at__gte=cutoff,
    )

    queryset = queryset.order_by("-created_at", "-id").prefetch_related("items")
    return queryset


if __name__ == "__main__":
    create_tables(Customer, Order, OrderItem)
    now = timezone.now()
    ann, bob = Customer.objects.create(name="Ann"), Customer.objects.create(name="Bob")

    newest = Order.objects.create(customer=ann, status="paid", created_at=now - timedelta(days=1))
    middle = Order.objects.create(customer=ann, status="paid", created_at=now - timedelta(days=5))
    Order.objects.create(customer=ann, status="paid", created_at=now - timedelta(days=40))  # too old
    Order.objects.create(customer=ann, status="pending", created_at=now - timedelta(days=1))  # not paid
    Order.objects.create(customer=bob, status="paid", created_at=now - timedelta(days=1))  # other customer
    for order in (newest, middle):
        for n in range(3):
            OrderItem.objects.create(order=order, name=f"item{n}")

    with count_queries() as queries:
        queryset = get_recent_paid_orders(ann.id, 30)
    assert len(queries) == 0, "the function must NOT evaluate the queryset"
    print("queries while building the queryset:", len(queries))

    with count_queries() as queries:
        orders = list(queryset)
        names = [[item.name for item in order.items.all()] for order in orders]
    print("orders:", [o.id for o in orders], "| queries to read orders + all items:", len(queries))
    assert [o.id for o in orders] == [newest.id, middle.id], "newest first, only recent paid orders"
    assert all(len(n) == 3 for n in names)
    assert len(queries) == 2, f"expected 2 queries thanks to prefetch_related, got {len(queries)}"
    print("\nTask 5: all checks passed")
