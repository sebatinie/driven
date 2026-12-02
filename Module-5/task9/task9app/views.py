"""
Original code - bugs found and fixed here:

  1. `Product` was never imported.
  2. get_object_or_404 raises Http404, NOT ProductNotFound, so the 404 branch was dead code
     and a missing product fell into `except Exception` -> wrong 500.
  3. request.GET values are STRINGS: `discount_percent < 0` raised TypeError (-> 500).
  4. Discount maths used float/Decimal mixing: Decimal * float raises TypeError.
  5. The question says the view receives product_id and discount_percent as parameters;
     both the URL path and ?discount= query string are supported below.
  6. Prices should be rounded to cents (Decimal quantize), not printed as 799.9999999.
"""
import logging
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django.http import HttpResponse

from .exceptions import InsufficientStock, InvalidDiscount, ProductNotFound
from .models import Product

logger = logging.getLogger(__name__)


def _load_product(product_id):
    try:
        return Product.objects.get(pk=product_id)
    except Product.DoesNotExist as exc:
        raise ProductNotFound(f"Product {product_id} does not exist") from exc


def _parse_discount(raw):
    try:
        value = Decimal(str(raw).strip())
    except InvalidOperation as exc:
        raise InvalidDiscount(f"Discount {raw!r} is not a number") from exc
    if not value.is_finite() or value < 0 or value > 100:
        raise InvalidDiscount("Discount out of range (0-100)")
    return value


def get_product_price(request, product_id, discount_percent=None):
    """Always returns an HttpResponse, whatever goes wrong."""
    try:
        if product_id <= 0:
            raise ProductNotFound("Invalid product ID")

        product = _load_product(product_id)

        raw_discount = discount_percent if discount_percent is not None else request.GET.get("discount", "0")
        discount = _parse_discount(raw_discount)

        if product.stock <= 0:
            raise InsufficientStock("No stock available")

        discounted = product.price * (Decimal(100) - discount) / Decimal(100)
        discounted = discounted.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return HttpResponse(f"Price: {discounted}")

    except ProductNotFound:
        return HttpResponse("Product not found", status=404)
    except InvalidDiscount:
        return HttpResponse("Invalid discount value", status=400)
    except InsufficientStock:
        return HttpResponse("Product out of stock", status=503)
    except Exception:
        logger.exception("Unexpected error in get_product_price(%s)", product_id)
        return HttpResponse("Server error", status=500)
