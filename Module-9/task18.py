"""
Module 9 - Q18: order_totals(customer_ids)

{customer_id: sum of that customer's order totals} using ONE query (values() + annotate(Sum)).
  not a list           -> TypeError
  non-int item (bool excluded) -> ValueError
  empty list           -> {} without touching the database
  customer with no orders -> 0

Run:  python task18.py
"""
from decimal import Decimal

from _orm_env import count_queries, create_tables, setup

setup()

from django.db import models  # noqa: E402
from django.db.models import Sum  # noqa: E402


class Order(models.Model):
    customer_id = models.IntegerField()
    total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        app_label = "shop"


def order_totals(customer_ids):
    if not isinstance(customer_ids, list):
        raise TypeError("customer_ids must be a list")
    if any(isinstance(cid, bool) or not isinstance(cid, int) for cid in customer_ids):
        raise ValueError("customer_ids must contain only integers")
    if not customer_ids:
        return {}

    rows = (
        Order.objects.filter(customer_id__in=customer_ids)
        .order_by()  # clear any default ordering so it cannot leak into GROUP BY
        .values("customer_id")
        .annotate(total_sum=Sum("total"))
    )
    sums = {row["customer_id"]: row["total_sum"] for row in rows}
    return {cid: sums.get(cid, 0) for cid in customer_ids}


if __name__ == "__main__":
    create_tables(Order)
    Order.objects.create(customer_id=1, total=Decimal("10.00"))
    Order.objects.create(customer_id=1, total=Decimal("20.00"))
    Order.objects.create(customer_id=3, total=Decimal("99.00"))  # not requested

    with count_queries() as queries:
        result = order_totals([1, 2])
    print(result)
    assert result == {1: Decimal("30.00"), 2: 0}  # the question's example
    assert len(queries) == 1
    assert isinstance(result[1], Decimal)

    with count_queries() as queries:
        assert order_totals([]) == {}
    assert len(queries) == 0, "empty list must not query the database"

    for bad, exc in (((1, 2), TypeError), ("12", TypeError), (None, TypeError), ([1, "2"], ValueError), ([1, True], ValueError), ([1.5], ValueError)):
        try:
            order_totals(bad)
        except exc:
            pass
        else:
            raise AssertionError(f"expected {exc.__name__} for {bad!r}")
    print("validation: TypeError / ValueError / empty list behave as specified")
    print("\nTask 18: all checks passed")
