"""
Module 7 - Q9: fix count_valid_tokens(tokens, now)

A token is valid when revoked is False AND expires_at > now.

Bugs in the original:
  1. `revoked or expires_at > now: continue` skipped tokens that were still VALID (not yet expired)
     and counted the expired ones. The skip condition must be `revoked or expires_at <= now`.
  2. The result was sorted by count ascending, which the question never asked for (and with ties
     it was arbitrary). The counts dict is now returned in first-seen user order.
Users with no valid token are not included (same as the original).

Run:  python task9.py
"""


def count_valid_tokens(tokens, now):
    counts = {}
    for token in tokens:
        expires_at = token.get("expires_at")
        if token.get("revoked") or expires_at is None or expires_at <= now:
            continue
        user = token["user"]
        counts[user] = counts.get(user, 0) + 1
    return counts


if __name__ == "__main__":
    tokens = [
        {"user": "ann", "revoked": False, "expires_at": 150},  # valid (the question's example)
        {"user": "ann", "revoked": False, "expires_at": 100},  # expires exactly now -> not valid
        {"user": "ann", "revoked": True, "expires_at": 500},  # revoked
        {"user": "ann", "revoked": False, "expires_at": 101},  # valid
        {"user": "bob", "revoked": False, "expires_at": 90},  # expired
        {"user": "cy", "revoked": False, "expires_at": 999},  # valid
    ]
    result = count_valid_tokens(tokens, 100)
    print(result)
    assert result == {"ann": 2, "cy": 1}
    assert count_valid_tokens([], 100) == {}
    print("\nTask 9: all checks passed")
