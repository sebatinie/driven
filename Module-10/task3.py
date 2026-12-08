"""
Module 10 - Q3: fix get_order(conn, raw_id) and list_user_orders(conn, user_id)

Bugs in the original:
  1. SQL INJECTION BY FORMATTING: "... WHERE id = %s" % raw_id. Even though isdigit() was checked,
     the string is spliced into SQL, which the question forbids. Now: `WHERE id = ?` with int(raw_id).
  2. str.isdigit() is NOT "is an ASCII number": it is True for characters such as "²" or Arabic-Indic
     digits, and int("²") then raises ValueError. Require raw_id.isascii() and raw_id.isdigit().
  3. A non-string raw_id (None, an int) crashed with AttributeError; it now returns None.
  4. Huge numbers ("9" * 30) raise OverflowError inside sqlite3; treated as "no such order" -> None.
  5. list_user_orders returned rows[1:], silently DROPPING the first order; it now returns all rows
     (ordered by id so the result is deterministic).
  6. The cursor is always closed.

Run:  python task3.py
"""
import sqlite3


def get_order(conn, raw_id):
    if not isinstance(raw_id, str) or not (raw_id.isascii() and raw_id.isdigit()):
        return None  # rejected WITHOUT touching the database

    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, user_id, total FROM orders WHERE id = ?", (int(raw_id),))
        return cursor.fetchone()  # a tuple, or None when nothing matches
    except OverflowError:
        return None
    finally:
        cursor.close()


def list_user_orders(conn, user_id):
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, total FROM orders WHERE user_id = ? ORDER BY id", (user_id,))
        return cursor.fetchall()
    finally:
        cursor.close()


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, total REAL)")
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?)", [(1, 7, 10.0), (2, 7, 20.0), (3, 8, 30.0)])

    statements = []
    conn.set_trace_callback(statements.append)  # records every SQL statement actually executed

    assert get_order(conn, "2") == (2, 7, 20.0)
    assert get_order(conn, "999") is None
    print("valid ids               -> (2, 7, 20.0) and None for a missing order")

    statements.clear()
    for bad in ("abc", "", "1 OR 1=1", "1; DROP TABLE orders", "-5", "1.5", " 2", "²", "٣", None, 2, ["2"]):
        assert get_order(conn, bad) is None, repr(bad)
    assert statements == [], f"rejected ids must not reach the database, but ran: {statements}"
    assert get_order(conn, "9" * 30) is None  # integer too large for SQLite
    print("non-numeric ids         -> None, and ZERO queries were run")

    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 3, "table untouched"

    assert list_user_orders(conn, 7) == [(1, 10.0), (2, 20.0)], "first row must NOT be dropped"
    assert list_user_orders(conn, 99) == []
    print("list_user_orders(7)     ->", list_user_orders(conn, 7))
    print("\nTask 3: all checks passed")
