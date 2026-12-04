"""
Module 7 - Q16: visible_orders(orders, user)

admin   -> every order
manager -> every order whose status is not "draft"
others  -> only orders where owner_id == user id
Original order is preserved.

Run:  python task16.py
"""


def visible_orders(orders, user):
    roles = user.get("roles") or set()

    if "admin" in roles:
        return list(orders)
    if "manager" in roles:
        return [order for order in orders if order.get("status") != "draft"]
    return [order for order in orders if order.get("owner_id") == user.get("id")]


if __name__ == "__main__":
    orders = [
        {"id": 1, "owner_id": 3, "status": "draft"},
        {"id": 2, "owner_id": 3, "status": "paid"},
        {"id": 3, "owner_id": 7, "status": "draft"},
    ]
    manager = visible_orders(orders, {"id": 7, "roles": {"manager"}})
    print("manager:", manager)
    assert manager == [{"id": 2, "owner_id": 3, "status": "paid"}]  # the question's example

    assert visible_orders(orders, {"id": 1, "roles": {"admin"}}) == orders
    assert visible_orders(orders, {"id": 7, "roles": {"customer"}}) == [orders[2]]
    assert visible_orders(orders, {"id": 7, "roles": set()}) == [orders[2]]
    assert visible_orders(orders, {"id": 7, "roles": None}) == [orders[2]]
    assert visible_orders(orders, {"id": 99, "roles": {"customer"}}) == []
    assert visible_orders(orders, {"id": 3, "roles": {"admin", "manager"}}) == orders  # admin wins
    print("\nTask 16: all checks passed")
