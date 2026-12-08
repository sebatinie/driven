"""
Module 10 - Q1: count_orders_by_status(conn, customer_email)

Parameterised query: the email is passed as a bound parameter (?), never spliced into the SQL, so
quotes in o'brien@example.com are just data. GROUP BY does the counting in the database and
ORDER BY count DESC, status ASC does the sorting there too; dict() keeps that order.

Run:  python task1.py      (standard library only)
"""
import sqlite3


def count_orders_by_status(conn, customer_email):
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT status, COUNT(*) AS order_count "
            "FROM orders WHERE customer_email = ? "
            "GROUP BY status "
            "ORDER BY order_count DESC, status ASC",
            (customer_email,),
        )
        return {status: count for status, count in cursor.fetchall()}
    finally:
        cursor.close()


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_email TEXT, status TEXT)")
    conn.executemany(
        "INSERT INTO orders (customer_email, status) VALUES (?, ?)",
        [
            ("ann@example.com", "shipped"),
            ("ann@example.com", "shipped"),
            ("ann@example.com", "pending"),
            ("o'brien@example.com", "paid"),
            ("o'brien@example.com", "paid"),
            ("o'brien@example.com", "cancelled"),
            ("o'brien@example.com", "pending"),
            ("bob@example.com", "shipped"),
        ],
    )

    result = count_orders_by_status(conn, "ann@example.com")
    print(result)
    assert result == {"shipped": 2, "pending": 1}  # the question's example
    assert list(result) == ["shipped", "pending"]

    quoted = count_orders_by_status(conn, "o'brien@example.com")  # quotes are handled safely
    print(quoted)
    assert quoted == {"paid": 2, "cancelled": 1, "pending": 1}
    assert list(quoted) == ["paid", "cancelled", "pending"], "ties on count are sorted by status ascending"

    attack = count_orders_by_status(conn, "x' OR '1'='1")  # an injection attempt is just an unknown email
    assert attack == {}
    assert count_orders_by_status(conn, "nobody@example.com") == {}
    print("\nTask 1: all checks passed")
