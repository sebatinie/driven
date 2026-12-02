"""
Module 5 - Task 6: map order-processing exceptions to HTTP-style responses

ValidationError -> 400, PaymentError -> 402, InventoryError -> 404,
anything else -> 500 'Internal Server Error'.

Run:  python task6.py
"""


class ValidationError(Exception):
    pass


class PaymentError(Exception):
    pass


class InventoryError(Exception):
    pass


def process_order(order):
    """Stand-in for the real function (the question leaves it as `pass`).
    The demo drives the failure type through keys in the order dict."""
    if not order.get("items"):
        raise ValidationError("Order has no items")
    if order.get("card") == "declined":
        raise PaymentError("Card was declined")
    if order.get("out_of_stock"):
        raise InventoryError("Item is out of stock")
    if order.get("crash"):
        raise RuntimeError("something unexpected")


def handle_order_request(order):
    try:
        process_order(order)
    except ValidationError as exc:
        return {"status_code": 400, "message": f"Validation failed: {exc}"}
    except PaymentError as exc:
        return {"status_code": 402, "message": f"Payment failed: {exc}"}
    except InventoryError as exc:
        return {"status_code": 404, "message": f"Inventory check failed: {exc}"}
    except Exception:
        return {"status_code": 500, "message": "Internal Server Error"}

    return {"status_code": 200, "message": "Order processed successfully"}


if __name__ == "__main__":
    cases = [
        ({"items": ["pen"]}, 200),
        ({"items": []}, 400),
        ({"items": ["pen"], "card": "declined"}, 402),
        ({"items": ["pen"], "out_of_stock": True}, 404),
        ({"items": ["pen"], "crash": True}, 500),
    ]
    for order, code in cases:
        result = handle_order_request(order)
        print(f"{order!s:55} -> {result}")
        assert result["status_code"] == code
    assert handle_order_request({"items": ["pen"], "crash": True})["message"] == "Internal Server Error"
    print("\nTask 6: all checks passed")
