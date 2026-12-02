"""
Module 5 - Task 7 (multiple choice): answer is B

    except Exception: return render(... 'Product not found')

B. The except clause catches ALL exceptions, including database connection
   errors, so a missing product and a real DB problem look identical.

Run:  python task7.py   (pure Python; uses stand-ins for the Django classes)
"""


class ObjectDoesNotExist(Exception):  # stand-in for django.core.exceptions.ObjectDoesNotExist
    pass


class OperationalError(Exception):  # stand-in for django.db.OperationalError
    pass


def lookup(product_id, db_up=True):
    if not db_up:
        raise OperationalError("could not connect to database")
    if product_id != 1:
        raise ObjectDoesNotExist("no such product")
    return {"id": 1}


def product_detail_bad(product_id, db_up=True):
    try:
        return lookup(product_id, db_up)
    except Exception:
        return "error.html: Product not found"  # wrong message when the DB is down


def product_detail_good(product_id, db_up=True):
    try:
        return lookup(product_id, db_up)
    except ObjectDoesNotExist:
        return "404 page: Product not found"
    except OperationalError:
        return "500 page: Service temporarily unavailable"


if __name__ == "__main__":
    print("Bad  / missing product:", product_detail_bad(99))
    print("Bad  / database down  :", product_detail_bad(1, db_up=False), "  <-- misleading")
    print("Good / missing product:", product_detail_good(99))
    print("Good / database down  :", product_detail_good(1, db_up=False))
    print(
        "\nAnswer: B\n"
        "A is wrong: .get() raises DoesNotExist (an ObjectDoesNotExist subclass), not ValueError.\n"
        "C is wrong: the code is not 'correct but inefficient'; it hides real errors.\n"
        "D is wrong: render() in an except block needs no transaction.rollback()."
    )
