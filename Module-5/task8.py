"""
Module 5 - Task 8 (multiple choice): answer is C

For an error that only arises inside one view's business logic (e.g. form
validation), catch it locally with try/except: you know the exact context,
can give a specific message, and can recover without touching other views.
Global handlers/middleware/404.html/500.html are for cross-cutting errors.

Run:  python task8.py   (pure Python demo)
"""


class ValidationError(Exception):
    pass


def validate_age(data):
    if not str(data.get("age", "")).isdigit():
        raise ValidationError("age must be a whole number")
    return int(data["age"])


def signup_view_local(data):
    """Approach 1: handle it where it happens, re-render the form with a precise message."""
    try:
        age = validate_age(data)
    except ValidationError as exc:
        return {"status": 400, "form_error": str(exc), "form_values": data}
    return {"status": 200, "age": age}


def signup_view_global_only(data):
    """Approach 2 only: the exception escapes the view. A site-wide 500 page can
    only show a generic message - the user's form input and context are lost."""
    return {"status": 200, "age": validate_age(data)}


if __name__ == "__main__":
    print("Local handling :", signup_view_local({"age": "abc", "name": "Sam"}))
    try:
        signup_view_global_only({"age": "abc"})
    except ValidationError:
        print("Global only    : exception escaped -> generic error page, no form context")
    print(
        "\nAnswer: C\n"
        "A is wrong: try/except does not 'bypass' Django; it is normal practice.\n"
        "B is wrong: error templates do not remove the need for local handling.\n"
        "D is wrong: the approaches differ in scope and ability to recover, not just style."
    )
