"""
Module 10 - Q4: find_orders_by_customer(conn, customer_name, status=None)

Returns [(order_id, customer_name, status, total), ...] sorted by order id. The status filter is
applied only when a status is given (None means "not given"). Parameterised queries only.

Run:  python task4.py
"""
import sqlite3


def find_orders_by_customer(conn, customer_name, status=None):
    query = "SELECT id, customer_name, status, total FROM orders WHERE customer_name = ?"
    params = [customer_name]

    if status is not None:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY id"

    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        cursor.close()


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_name TEXT, status TEXT, total REAL)")
    conn.executemany(
        "INSERT INTO orders (id, customer_name, status, total) VALUES (?, ?, ?, ?)",
        [
            (4, "Ann", "paid", 40.0),
            (1, "Ann", "paid", 10.0),
            (3, "Ann", "shipped", 30.0),
            (2, "Bob", "paid", 20.0),
            (5, "Dan O'Neil", "pending", 5.5),
        ],
    )

    both = find_orders_by_customer(conn, "Ann", "paid")
    print(both)
    assert both == [(1, "Ann", "paid", 10.0), (4, "Ann", "paid", 40.0)]

    everything = find_orders_by_customer(conn, "Ann")
    assert [row[0] for row in everything] == [1, 3, 4], "no status -> all of Ann's orders, sorted by id"
    assert find_orders_by_customer(conn, "Dan O'Neil") == [(5, "Dan O'Neil", "pending", 5.5)]

    for evil in ("Ann' OR '1'='1", "'; DROP TABLE orders; --"):
        assert find_orders_by_customer(conn, evil) == []
        assert find_orders_by_customer(conn, "Ann", evil) == []
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 5, "table untouched by injection attempts"
    print("injection attempts      -> [] (data untouched)")
    print("\nTask 4: all checks passed")
