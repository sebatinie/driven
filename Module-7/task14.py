"""
Module 7 - Q14: can_perform(user, action)  (fixed role table, active flag)

admin: read/write/delete | editor: read/write | viewer: read
  ValueError  - unknown action, or unknown role (checked before the active flag)
  True        - user is active and the role grants the action
  False       - otherwise (inactive or missing `active` key counts as inactive)

Run:  python task14.py
"""

ROLE_ACTIONS = {
    "admin": {"read", "write", "delete"},
    "editor": {"read", "write"},
    "viewer": {"read"},
}
VALID_ACTIONS = {"read", "write", "delete"}


def can_perform(user, action):
    if action not in VALID_ACTIONS:
        raise ValueError(f"Unknown action: {action!r}")

    role = user.get("role")
    if not isinstance(role, str) or role not in ROLE_ACTIONS:
        raise ValueError(f"Unknown role: {role!r}")

    if not user.get("active", False):
        return False
    return action in ROLE_ACTIONS[role]


if __name__ == "__main__":
    assert can_perform({"role": "editor", "active": True}, "write") is True  # question's example
    assert can_perform({"role": "editor", "active": True}, "delete") is False
    assert can_perform({"role": "admin", "active": True}, "delete") is True
    assert can_perform({"role": "viewer", "active": True}, "read") is True
    assert can_perform({"role": "viewer", "active": True}, "write") is False
    assert can_perform({"role": "admin", "active": False}, "read") is False
    assert can_perform({"role": "admin"}, "read") is False  # missing active -> inactive
    for user, action in [
        ({"role": "admin", "active": True}, "execute"),
        ({"role": "ghost", "active": True}, "read"),
        ({"active": True}, "read"),
    ]:
        try:
            can_perform(user, action)
        except ValueError as exc:
            print(f"{user!s:35} {action:8} -> ValueError({exc})")
        else:
            raise AssertionError("expected ValueError")
    print("\nTask 14: all checks passed")
