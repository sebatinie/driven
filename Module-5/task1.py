"""
Module 5 - Task 1: fetch_user_data(user_id)

Wraps an external API call and converts three custom exceptions into
status dictionaries. Any other exception is deliberately NOT caught.

Run:  python task1.py
"""


# --- Assumed to already exist (the question says so); defined here so the file runs ---
class APITimeoutError(Exception):
    pass


class APIAuthenticationError(Exception):
    pass


class APIDataValidationError(Exception):
    pass


def get_user_from_api(user_id):
    """Stand-in for the external API call. Behaviour is driven by user_id for the demo."""
    if user_id == "slow":
        raise APITimeoutError("upstream took too long")
    if user_id == "forbidden":
        raise APIAuthenticationError("bad token")
    if user_id == "garbage":
        raise APIDataValidationError("payload failed schema validation")
    return {"id": user_id, "name": "Ada Lovelace"}


# --- The solution ---
def fetch_user_data(user_id):
    try:
        user_data = get_user_from_api(user_id)
    except APITimeoutError:
        return {"status": "timeout", "message": "Request timed out"}
    except APIAuthenticationError:
        return {"status": "auth_failed", "message": "Authentication failed"}
    except APIDataValidationError:
        return {"status": "invalid_data", "message": "Data validation failed"}
    return {"status": "success", "data": user_data}


if __name__ == "__main__":
    expected = {
        "slow": {"status": "timeout", "message": "Request timed out"},
        "forbidden": {"status": "auth_failed", "message": "Authentication failed"},
        "garbage": {"status": "invalid_data", "message": "Data validation failed"},
        42: {"status": "success", "data": {"id": 42, "name": "Ada Lovelace"}},
    }
    for uid, want in expected.items():
        got = fetch_user_data(uid)
        print(f"fetch_user_data({uid!r:11}) -> {got}")
        assert got == want, f"unexpected result for {uid!r}"
    print("\nTask 1: all checks passed")
