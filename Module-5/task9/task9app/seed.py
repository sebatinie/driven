from decimal import Decimal

from .models import Product


def seed():
    laptop, _ = Product.objects.get_or_create(name="Laptop", defaults={"price": Decimal("1000.00"), "stock": 5})
    mouse, _ = Product.objects.get_or_create(name="Mouse", defaults={"price": Decimal("25.00"), "stock": 0})
    return {"in_stock": laptop.pk, "out_of_stock": mouse.pk}
