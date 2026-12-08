"""
Module 10 - Q2: find_orders(conn, customer_name, status)

Rows (as tuples, ordered by id) whose `customer` equals customer_name and whose `status` equals
status. If status is None the status filter is left out. Only the SHAPE of the SQL (whether the
status clause is present) depends on code; both user values travel as ? parameters.

Run:  python task2.py
"""
import sqlite3


def find_orders(conn, customer_name, status):
    cursor = conn.cursor()

    query = "SELECT * FROM orders WHERE customer = ?"
    params = [customer_name]
    if status is not None:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY id"

    try:
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        cursor.close()


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, status TEXT, total REAL)")
    conn.executemany(
        "INSERT INTO orders (id, customer, status, total) VALUES (?, ?, ?, ?)",
        [
            (3, "Ann", "shipped", 30.0),
            (1, "Ann", "paid", 10.0),
            (2, "Bob", "paid", 20.0),
            (4, "Ann", "paid", 40.0),
            (5, "O'Brien", "paid", 50.0),
        ],
    )

    assert find_orders(conn, "Ann", "paid") == [(1, "Ann", "paid", 10.0), (4, "Ann", "paid", 40.0)]
    print("customer + status       ->", find_orders(conn, "Ann", "paid"))

    assert [r[0] for r in find_orders(conn, "Ann", None)] == [1, 3, 4]  # None -> no status filter, sorted by id
    print("status=None             ->", [r[0] for r in find_orders(conn, "Ann", None)])

    assert find_orders(conn, "O'Brien", "paid") == [(5, "O'Brien", "paid", 50.0)]  # quotes are fine
    assert find_orders(conn, "Ann", "paid' OR '1'='1") == []  # injection attempts match nothing
    assert find_orders(conn, "' OR '1'='1", None) == []
    assert find_orders(conn, "Zed", "paid") == []
    print("injection attempts      -> []")
    print("\nTask 2: all checks passed")
