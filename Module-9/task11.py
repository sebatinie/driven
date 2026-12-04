"""
Module 9 - Q11: place_order(product_id, quantity)

  None for: non-positive / non-integer quantity (bool excluded), unknown product, not enough stock.
  Otherwise: stock reduced and an Order created - all inside ONE transaction, with the product row
  locked via select_for_update() so two concurrent orders cannot both pass the stock check
  ("oversell"). The lock is held until the transaction commits.

Note: SQLite (used by this demo) ignores SELECT ... FOR UPDATE; the row lock is effective on
PostgreSQL / MySQL (InnoDB) / Oracle, which is where you would run this for real.

Run:  python task11.py
"""
from _orm_env import create_tables, setup

setup()

from django.db import models, transaction  # noqa: E402


class Product(models.Model):
    name = models.CharField(max_length=50)
    stock = models.IntegerField(default=0)

    class Meta:
        app_label = "shop"


class Order(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    class Meta:
        app_label = "shop"


def place_order(product_id, quantity):
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        return None

    with transaction.atomic():
        product = Product.objects.select_for_update().filter(pk=product_id).first()

        if product is None:
            return None

        if product.stock < quantity:
            return None

        product.stock -= quantity
        product.save(update_fields=["stock"])

        return Order.objects.create(product=product, quantity=quantity)


if __name__ == "__main__":
    create_tables(Product, Order)
    widget = Product.objects.create(name="Widget", stock=5)

    order = place_order(widget.id, 3)
    assert order is not None and order.product_id == widget.id and order.quantity == 3
    assert Product.objects.get(pk=widget.id).stock == 2
    print("place_order(widget, 3) ->", order.id, "| stock now 2")

    assert place_order(widget.id, 3) is None  # only 2 left
    assert Product.objects.get(pk=widget.id).stock == 2, "failed order must not touch stock"
    assert place_order(widget.id, 2) is not None  # exactly the remaining stock is fine
    assert Product.objects.get(pk=widget.id).stock == 0
    assert place_order(9999, 1) is None  # unknown product
    for bad in (0, -1, 2.5, "3", None, True):
        assert place_order(widget.id, bad) is None, bad
    assert Order.objects.count() == 2
    print("insufficient stock / unknown product / invalid quantity -> None, nothing created")
    print("\nTask 11: all checks passed")
