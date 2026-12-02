"""
Module 5 - Task 11 (multiple choice): answer is D

Catch ONLY the custom exception; anything else propagates naturally to
Django's error handling. B and C swallow every exception and return 404,
hiding real bugs.

Caveat worth knowing: A and D are behaviourally the same (A just binds an
unused `as e`). Also, Product.objects.get() raises Product.DoesNotExist, not
a custom ProductNotFound, so in real code you would raise ProductNotFound
yourself (see the helper below) for the handler to ever trigger.

Run:  python task11.py   (pure Python demo)
"""


class ProductNotFound(Exception):
    pass


class DatabaseExploded(Exception):
    pass


def get_product(product_id):
    if product_id == 0:
        raise ProductNotFound(product_id)
    if product_id < 0:
        raise DatabaseExploded("unrelated failure")
    return {"id": product_id}


def view_d(product_id):
    try:
        return get_product(product_id)
    except ProductNotFound:
        return "404 Product not found"


def view_c(product_id):
    try:
        return get_product(product_id)
    except Exception:
        return "404 Product not found"


if __name__ == "__main__":
    print("D, missing product :", view_d(0))
    try:
        view_d(-1)
    except DatabaseExploded:
        print("D, unrelated error : propagated (correct - Django can log it / show a 500)")
    print("C, unrelated error :", view_c(-1), " <-- wrong: real bug disguised as a 404")
    print("\nAnswer: D")
