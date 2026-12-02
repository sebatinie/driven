"""
Module 5 - Task 2: fix the buggy order view

NOTE: the original buggy code is not included in the .docx, so the "BEFORE"
version below is a reconstruction of the typical mistakes this question
describes. The "AFTER" version is the working solution.

Requires Django (pip install -r requirements.txt).  Run:  python task2.py
"""
import json
import logging

import django
from django.conf import settings

if not settings.configured:
    settings.configure(DEBUG=False, SECRET_KEY="demo", ALLOWED_HOSTS=["*"], USE_TZ=True)
    django.setup()

from django.http import JsonResponse  # noqa: E402
from django.test import RequestFactory  # noqa: E402

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# BEFORE (reconstructed) - what is wrong with it:
#
#   def order_view(request, order_id):
#       try:
#           order = get_order(order_id)
#           check_stock(order)
#           return JsonResponse(order)
#       except Exception as e:                       # BUG 1: catch-all is FIRST, so the
#           return JsonResponse({"message": str(e)}, status=500)   # specific handlers below are unreachable
#       except OrderNotFoundError:
#           return JsonResponse({"message": "Order not found", "status": 404})   # BUG 2: 404 put in the body,
#       except InsufficientStockError:                                            #        HTTP status stays 200
#           return JsonResponse({"message": "Insufficient stock", "status": 400})
#                                                    # BUG 3: unexpected errors are never logged
#                                                    # BUG 4: str(e) leaks internal details to the client
# ---------------------------------------------------------------------------


class OrderNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


# In-memory stand-in for a database so this file needs no models.
ORDERS = {
    1: {"id": 1, "item": "keyboard", "quantity": 2, "stock": 10},
    2: {"id": 2, "item": "monitor", "quantity": 5, "stock": 1},
    3: {"id": 3, "item": "cable", "quantity": None, "stock": 10},  # corrupt row -> TypeError
}


def get_order(order_id):
    try:
        return ORDERS[order_id]
    except KeyError as exc:
        raise OrderNotFoundError(f"Order {order_id} does not exist") from exc


def check_stock(order):
    if order["quantity"] > order["stock"]:  # TypeError when quantity is None
        raise InsufficientStockError(f"Only {order['stock']} of {order['item']} left")


# AFTER - fixed view
def order_view(request, order_id):
    try:
        order = get_order(order_id)
        check_stock(order)
        return JsonResponse(order, status=200)
    except OrderNotFoundError:  # specific handlers first...
        return JsonResponse({"status": "error", "message": "Order not found"}, status=404)
    except InsufficientStockError:
        return JsonResponse({"status": "error", "message": "Insufficient stock"}, status=400)
    except Exception:  # ...catch-all LAST
        logger.exception("Unexpected error while processing order %s", order_id)
        return JsonResponse({"status": "error", "message": "Internal server error"}, status=500)


if __name__ == "__main__":
    logging.basicConfig(level=logging.CRITICAL)  # keep the expected traceback out of the demo output
    rf = RequestFactory()
    cases = [(1, 200), (999, 404), (2, 400), (3, 500)]
    for order_id, expected_status in cases:
        response = order_view(rf.get(f"/orders/{order_id}/"), order_id)
        print(f"order {order_id:>3} -> HTTP {response.status_code} {json.loads(response.content)}")
        assert response.status_code == expected_status
    print("\nTask 2: all checks passed")
