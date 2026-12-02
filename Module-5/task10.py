"""
Module 5 - Task 10 (multiple choice): answer is D

InvalidOrderException is NOT caught by `except ValueError` (custom exceptions
derive from Exception, not ValueError) so it propagates out of the view.
But the "custom error handler for InvalidOrderException" never fires either:
Django has no setting for per-exception handlers - only handler400/403/404/500
(and middleware's process_exception). An uncaught exception just becomes a 500.

NOTE: option D is cut off in the source .docx; this follows the keyed answer.

Run:  python task10.py   (pure Python demo)
"""


class InvalidOrderException(Exception):
    pass


def process_order(order_id):
    raise InvalidOrderException("Order is invalid")


def order_view(order_id):
    try:
        process_order(order_id)
        return {"status": "success"}
    except ValueError:
        return {"status": "error", "message": "Invalid order ID"}


if __name__ == "__main__":
    print("issubclass(InvalidOrderException, ValueError):", issubclass(InvalidOrderException, ValueError))
    try:
        order_view("abc")
    except InvalidOrderException as exc:
        print(f"Exception propagated out of the view: {exc!r}")
        print("-> Django would turn this into a generic 500 (settings can't route it to a custom handler).")

    print(
        "\nFix: catch it explicitly in the view, or in middleware via process_exception():\n"
        "    except InvalidOrderException: return JsonResponse({...}, status=400)\n"
        "\nAnswer: D\n"
        "A is wrong: the view does not catch it with a broader clause (ValueError is not broader).\n"
        "B is wrong: custom exceptions do not inherit from ValueError.\n"
        "C is wrong: handlers are not limited to background tasks/signals."
    )
