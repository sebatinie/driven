"""
Module 7 - Q6: build_token_claims(users, now)

Skip disabled users; for the rest build
  {"sub": str(id), "email", "roles": sorted unique, "iat": int(now), "exp": now + 3600}
keeping the input order.

Run:  python task6.py
"""

TOKEN_LIFETIME_SECONDS = 3600


def build_token_claims(users, now):
    issued_at = int(now)
    claims = []
    for user in users:
        if user.get("disabled"):
            continue
        claims.append(
            {
                "sub": str(user["id"]),
                "email": user["email"],
                "roles": sorted(set(user.get("roles") or [])),
                "iat": issued_at,
                "exp": issued_at + TOKEN_LIFETIME_SECONDS,
            }
        )
    return claims


if __name__ == "__main__":
    users = [{"id": 7, "email": "a@x.io", "roles": ["admin", "user", "admin"], "disabled": False}]
    result = build_token_claims(users, 1000)
    print(result)
    assert result == [{"sub": "7", "email": "a@x.io", "roles": ["admin", "user"], "iat": 1000, "exp": 4600}]

    mixed = [
        {"id": 1, "email": "one@x.io", "roles": ["z", "a"], "disabled": False},
        {"id": 2, "email": "two@x.io", "roles": ["a"], "disabled": True},
        {"id": 3, "email": "three@x.io", "roles": [], "disabled": False},
    ]
    result = build_token_claims(mixed, 50.9)
    assert [c["sub"] for c in result] == ["1", "3"], "disabled skipped, order kept"
    assert result[0]["roles"] == ["a", "z"] and result[0]["iat"] == 50 and result[0]["exp"] == 3650
    assert build_token_claims([], 1) == []
    print("\nTask 6: all checks passed")
