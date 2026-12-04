"""
Module 7 - Q1: can_perform(user, action, roles)   (RBAC with a role -> actions map)

Run:  python task1.py
"""


def can_perform(user, action, roles):
    if user.get("suspended"):  # suspended users are denied everything, whatever their roles
        return False

    for role_name in user.get("roles") or []:  # roles may be None or missing
        if action in roles.get(role_name, ()):  # unknown role -> grants nothing
            return True
    return False


if __name__ == "__main__":
    roles = {"admin": {"order:read", "order:cancel"}, "viewer": {"order:read"}}
    checks = [
        (({"id": 1, "roles": ["viewer"]}, "order:cancel"), False),
        (({"id": 1, "roles": ["viewer"]}, "order:read"), True),
        (({"id": 2, "roles": ["viewer", "admin"]}, "order:cancel"), True),
        (({"id": 3, "roles": []}, "order:read"), False),
        (({"id": 4, "roles": None}, "order:read"), False),
        (({"id": 5}, "order:read"), False),
        (({"id": 6, "roles": ["ghost", "viewer"]}, "order:read"), True),
        (({"id": 7, "roles": ["ghost"]}, "order:read"), False),
        (({"id": 8, "roles": ["admin"], "suspended": True}, "order:read"), False),
    ]
    for (user, action), want in checks:
        got = can_perform(user, action, roles)
        print(f"{user!s:55} {action:13} -> {got}")
        assert got is want
    print("\nTask 1: all checks passed")
