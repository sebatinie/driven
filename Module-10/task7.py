"""
Module 10 - Q7: fix find_order_ids(conn, customer_id, status)

Bugs in the original:
  1. SQL INJECTION: `status` was concatenated into the SQL text ("... status = '" + status + "'").
  2. `%s` is not the sqlite3 placeholder (sqlite3 uses `?`), so the customer_id part failed outright.
  3. `(customer_id)` is NOT a tuple - it is just the number in parentheses. A one-element tuple needs
     a trailing comma, and here two values are needed anyway: (customer_id, status).
  4. The final `return []` after the try/finally was unreachable dead code.
Kept: the try/finally that closes the cursor even when the query fails.

Run:  python task7.py
"""
import sqlite3


def find_order_ids(conn, customer_id, status):
    cursor = conn.cursor()
    query = "SELECT id FROM orders WHERE customer_id = ? AND status = ? ORDER BY id"
    try:
        cursor.execute(query, (customer_id, status))
        rows = cursor.fetchall()
        return [row[0] for row in rows]
    finally:
        cursor.close()


if __name__ == "__main__":
    class SpyCursor(sqlite3.Cursor):
        def close(self):
            self.was_closed = True
            super().close()

    class SpyConnection(sqlite3.Connection):
        """Remembers every cursor handed out so the demo can check they were closed."""

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.cursors = []

        def cursor(self, factory=SpyCursor):
            cursor = super().cursor(factory)
            cursor.was_closed = False
            self.cursors.append(cursor)
            return cursor

    conn = sqlite3.connect(":memory:", factory=SpyConnection)
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, status TEXT)")
    conn.executemany(
        "INSERT INTO orders (id, customer_id, status) VALUES (?, ?, ?)",
        [(104, 7, "shipped"), (101, 7, "shipped"), (102, 7, "pending"), (103, 8, "shipped")],
    )

    result = find_order_ids(conn, 7, "shipped")
    print("find_order_ids(conn, 7, 'shipped') ->", result)
    assert result == [101, 104]  # the question's example (sorted)
    assert find_order_ids(conn, 7, "cancelled") == []

    attack = "shipped' OR '1'='1"
    assert find_order_ids(conn, 7, attack) == [], "injection must not widen the result"
    assert find_order_ids(conn, "7 OR 1=1", "shipped") == []
    print("injection attempts      -> []")
    assert all(c.was_closed for c in conn.cursors), "cursor must be closed after success"

    conn.execute("DROP TABLE orders")  # make the query fail
    before = len(conn.cursors)
    try:
        find_order_ids(conn, 7, "shipped")
    except sqlite3.OperationalError as exc:
        print("failing query raised    ->", exc)
    else:
        raise AssertionError("expected OperationalError")
    assert len(conn.cursors) == before + 1 and conn.cursors[-1].was_closed, "cursor must close on failure too"
    print("cursor closed even when the query fails")
    print("\nTask 7: all checks passed")
