"""
Module 7 - Q3: authenticate_api_key(request_headers, valid_keys)

Header format: "Authorization: ApiKey <key>"  (scheme name is case-insensitive)
  header absent                                   -> PermissionError("missing credentials")
  wrong scheme / no key / blank key / unknown key -> PermissionError("invalid credentials")

Run:  python task3.py
"""


def authenticate_api_key(request_headers, valid_keys):
    header = request_headers.get("Authorization")
    if header is None:
        raise PermissionError("missing credentials")

    if not isinstance(header, str):
        raise PermissionError("invalid credentials")

    parts = header.strip().split(None, 1)  # [scheme, rest-of-header]
    if len(parts) != 2 or parts[0].lower() != "apikey":
        raise PermissionError("invalid credentials")

    key = parts[1].strip()
    if not key or key not in valid_keys:  # `in` (not truthiness) so a user id of 0 still works
        raise PermissionError("invalid credentials")

    return valid_keys[key]


if __name__ == "__main__":
    valid = {"abc123": 42, "zero": 0}

    assert authenticate_api_key({"Authorization": "ApiKey abc123"}, valid) == 42
    assert authenticate_api_key({"Authorization": "apikey abc123"}, valid) == 42
    assert authenticate_api_key({"Authorization": "APIKEY   abc123  "}, valid) == 42
    assert authenticate_api_key({"Authorization": "ApiKey zero"}, valid) == 0
    print("valid keys accepted (any scheme casing, extra whitespace, user id 0)")

    failures = [
        ({}, "missing credentials"),
        ({"Authorization": "Bearer abc123"}, "invalid credentials"),
        ({"Authorization": "ApiKey"}, "invalid credentials"),
        ({"Authorization": "ApiKey    "}, "invalid credentials"),
        ({"Authorization": "ApiKey nope"}, "invalid credentials"),
        ({"Authorization": ""}, "invalid credentials"),
    ]
    for headers, message in failures:
        try:
            authenticate_api_key(headers, valid)
        except PermissionError as exc:
            print(f"{headers!s:38} -> PermissionError({exc})")
            assert str(exc) == message
        else:
            raise AssertionError(f"expected PermissionError for {headers}")
    print("\nTask 3: all checks passed")
