"""
Module 7 - Q2: fix can_edit(user, post)

Bugs in the original:
  1. `if post["status"] = "draft":`  -> SyntaxError: assignment (=) instead of comparison (==).
  2. user.get("roles", []) returns None when roles is explicitly None -> `"admin" in None` TypeError.
     (`or []` handles both missing and None.)
  3. post["owner_id"] / post["status"] raise KeyError on incomplete posts; .get() is safer.
Rules: admin -> anything; editor -> own posts OR any draft post; everyone else -> False.

Run:  python task2.py
"""


def can_edit(user, post):
    roles = user.get("roles") or []

    if "admin" in roles:
        return True
    if "editor" not in roles:
        return False
    if post.get("owner_id") == user.get("id"):
        return True
    if post.get("status") == "draft":
        return True
    return False


if __name__ == "__main__":
    own = {"owner_id": 1, "status": "published"}
    other = {"owner_id": 2, "status": "published"}
    draft = {"owner_id": 2, "status": "draft"}
    checks = [
        ({"id": 9, "roles": ["admin"]}, other, True),
        ({"id": 1, "roles": ["editor"]}, own, True),
        ({"id": 1, "roles": ["editor"]}, other, False),
        ({"id": 1, "roles": ["editor"]}, draft, True),
        ({"id": 1, "roles": ["viewer"]}, own, False),
        ({"id": 1, "roles": None}, own, False),
        ({"id": 1}, own, False),
    ]
    for user, post, want in checks:
        got = can_edit(user, post)
        print(f"{user!s:32} {post!s:48} -> {got}")
        assert got is want
    print("\nTask 2: all checks passed")
