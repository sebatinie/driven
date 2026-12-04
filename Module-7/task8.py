"""
Module 7 - Q8: fix can_access(user, order, action)   (RBAC + department scoping)

Bugs in the original:
  1. Managers: `same_department or action == "view"` let a manager VIEW orders from ANY department.
     The rule is "approve AND view for their OWN department" -> department must match for both.
  2. Two users/orders that both lack a department (None == None) would have matched.
     A missing department must never grant access.
  3. `role not in ROLE_PERMISSIONS` raises TypeError if role is an unhashable value (e.g. a list);
     it is guarded by isinstance(role, str).
Admin may do anything; clerk may only view; no/unknown role -> False.

Run:  python task8.py
"""

ROLE_PERMISSIONS = {
    "admin": {"approve", "view", "delete"},
    "manager": {"approve", "view"},
    "clerk": {"view"},
}


def can_access(user, order, action):
    role = user.get("role")
    if not isinstance(role, str) or role not in ROLE_PERMISSIONS:
        return False

    if role == "admin":
        return True

    if action not in ROLE_PERMISSIONS[role]:
        return False

    if role == "manager":
        department = user.get("department")
        return department is not None and department == order.get("department")

    return True  # clerk, action already confirmed to be "view"


if __name__ == "__main__":
    sales_order = {"department": "sales"}
    hr_order = {"department": "hr"}
    manager = {"role": "manager", "department": "sales"}
    checks = [
        (manager, sales_order, "approve", True),  # the example from the question
        (manager, sales_order, "view", True),
        (manager, hr_order, "view", False),  # was True before the fix
        (manager, hr_order, "approve", False),
        (manager, sales_order, "delete", False),
        ({"role": "manager"}, {}, "view", False),  # None == None must not match
        ({"role": "admin"}, hr_order, "delete", True),
        ({"role": "clerk"}, hr_order, "view", True),
        ({"role": "clerk"}, hr_order, "approve", False),
        ({}, sales_order, "view", False),
        ({"role": None}, sales_order, "view", False),
        ({"role": "intern"}, sales_order, "view", False),
        ({"role": ["admin"]}, sales_order, "view", False),
    ]
    for user, order, action, want in checks:
        got = can_access(user, order, action)
        print(f"{user!s:46} {order!s:22} {action:8} -> {got}")
        assert got is want
    print("\nTask 8: all checks passed")
