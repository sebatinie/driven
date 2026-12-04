"""
Module 7 - Q11: permissions_by_role(users, role_permissions)

{role: sorted list of permissions}, counting only ACTIVE users. Every role in the mapping appears
(empty list if it has no active users). Users whose role is not in the mapping are ignored.
A user without an `active` key counts as inactive.

Run:  python task11.py
"""


def permissions_by_role(users, role_permissions):
    active_roles = {
        user.get("role") for user in users if user.get("active") and user.get("role") in role_permissions
    }
    return {
        role: sorted(perms) if role in active_roles else []
        for role, perms in role_permissions.items()
    }


if __name__ == "__main__":
    role_permissions = {
        "admin": {"delete", "read", "write"},
        "editor": {"write", "read"},
        "viewer": {"read"},
    }
    users = [
        {"name": "ann", "role": "admin", "active": False},
        {"name": "bob", "role": "editor", "active": True},
        {"name": "cy", "role": "editor", "active": True},
        {"name": "dee", "role": "ghost", "active": True},  # unknown role -> ignored
        {"name": "eve", "role": "viewer"},  # no `active` key -> inactive
    ]
    result = permissions_by_role(users, role_permissions)
    print(result)
    assert result == {"admin": [], "editor": ["read", "write"], "viewer": []}
    assert "ghost" not in result
    assert permissions_by_role([], role_permissions) == {"admin": [], "editor": [], "viewer": []}
    print("\nTask 11: all checks passed")
