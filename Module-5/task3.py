"""
Module 5 - Task 3: custom InvalidRequestError + standardised error responses

Run:  python task3.py
"""

REQUIRED_KEYS = ("user_id", "action", "value")


class InvalidRequestError(Exception):
    """Raised when the incoming request parameters are not valid."""


def validate_request(params):
    if not isinstance(params, dict):
        raise InvalidRequestError("Request parameters must be a dictionary")
    missing = [key for key in REQUIRED_KEYS if key not in params]
    if missing:
        raise InvalidRequestError(f"Missing required key(s): {', '.join(missing)}")


def handle_api_request(params):
    try:
        validate_request(params)
    except InvalidRequestError as exc:
        return {"status": "error", "message": str(exc), "code": "INVALID_REQUEST"}

    return {
        "status": "success",
        "message": "Request processed successfully",
        "data": {key.upper(): value for key, value in params.items()},
    }


if __name__ == "__main__":
    good = {"user_id": "123", "action": "delete", "value": 50}
    result = handle_api_request(good)
    print("valid input  ->", result)
    assert result == {
        "status": "success",
        "message": "Request processed successfully",
        "data": {"USER_ID": "123", "ACTION": "delete", "VALUE": 50},
    }

    bad = {"user_id": "123", "action": "delete"}
    result = handle_api_request(bad)
    print("missing key  ->", result)
    assert result == {
        "status": "error",
        "message": "Missing required key(s): value",
        "code": "INVALID_REQUEST",
    }

    result = handle_api_request("not a dict")
    print("wrong type   ->", result)
    assert result["code"] == "INVALID_REQUEST"
    print("\nTask 3: all checks passed")
