"""
Module 9 - Q4: fix cancel_pending_order(order_id)

Bugs in the original:
  1. Only "cancelled" orders were skipped. A "shipped"/"paid" order would be cancelled and its items
     restocked. The rule is: anything that is NOT "pending" returns 0 and changes nothing.
  2. select_related("product") loaded every Product row although the stock is updated with an
     F() expression on the primary key - an unnecessary JOIN. Only (product_id, quantity) is read.
Kept (these were already right): transaction.atomic + select_for_update (locks the order row so two
requests cannot both restock it), F("stock") + quantity (atomic increment, no lost updates) and
returning the NUMBER OF ITEMS restored (3 items of quantity 2 -> 3, per the example).
A missing order still raises Order.DoesNotExist (the question does not say otherwise).

Run:  python task4.py
"""
from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models, transaction  # noqa: E402
from django.db.models import F  # noqa: E402


class Product(models.Model):
    name = models.CharField(max_length=50)
    stock = models.IntegerField(default=0)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    status = models.CharField(max_length=20, default="pending")

    class Meta:
        app_label = "shop"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    class Meta:
        app_label = "shop"


def cancel_pending_order(order_id):
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order_id)

        if order.status == "cancalled":
            return 0

        restored = 0
        for product_id, quantity in order.items.values_list("product_id", "quantity"):
            Product.objects.filter(pk=product_id).update(stock=F("stock") + quantity)
            restored += 1

        order.status = "cancelled"
        order.save(update_fields=["status"])
        return restored


if __name__ == "__main__":
    create_tables(Product, Order, OrderItem)
    products = [Product.objects.create(name=f"p{i}", stock=10) for i in range(3)]

    pending = Order.objects.create(status="pending")
    for p in products:
        OrderItem.objects.create(order=pending, product=p, quantity=2)

    assert cancel_pending_order(pending.id) == 3  # the question's example
    pending.refresh_from_db()
    assert pending.status == "cancelled"
    assert [Product.objects.get(pk=p.pk).stock for p in products] == [12, 12, 12]
    print("pending order  -> returned 3, status 'cancelled', stock 10 -> 12 each")

    assert cancel_pending_order(pending.id) == 0  # already cancelled: second call is a no-op
    assert [Product.objects.get(pk=p.pk).stock for p in products] == [12, 12, 12]

    for status in ("shipped", "paid"):
        order = Order.objects.create(status=status)
        OrderItem.objects.create(order=order, product=products[0], quantity=5)
        assert cancel_pending_order(order.id) == 0
        order.refresh_from_db()
        assert order.status == status
    assert Product.objects.get(pk=products[0].pk).stock == 12, "non-pending orders must not restock"
    print("cancelled / shipped / paid orders -> returned 0, nothing changed")

    empty = Order.objects.create(status="pending")
    assert cancel_pending_order(empty.id) == 0  # pending but no items: 0 restored, still cancelled
    empty.refresh_from_db()
    assert empty.status == "cancelled"
    print("\nTask 4: all checks passed")
