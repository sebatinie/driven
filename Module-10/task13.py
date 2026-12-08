"""
Module 10 - Q13: fix find_user(conn, username)

Bugs in the original:
  1. SQL INJECTION: "... WHERE username = '%s'" % username. A name like  o'brien  broke the query
     (syntax error) and  ' OR '1'='1  returned an arbitrary user. Now a `?` parameter.
  2. `if not username` rejected "" and None but let non-strings through (123, b"x", ["a"]);
     the question wants empty OR non-string -> None.
  3. The cursor was not closed if execute() raised; now try/finally.
count_users() was already parameterised and is unchanged.

Run:  python task13.py
"""
import sqlite3


def find_user(conn, username):
    if not isinstance(username, str) or username == "":
        return None

    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, username, email FROM users WHERE username = ?", (username,))
        return cursor.fetchone()  # tuple or None
    finally:
        cursor.close()


def count_users(conn, username):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
    return cursor.fetchone()[0]


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, email TEXT)")
    conn.executemany(
        "INSERT INTO users (username, email) VALUES (?, ?)",
        [("ann", "ann@x.io"), ("o'brien", "ob@x.io"), ("bob", "bob@x.io")],
    )

    assert find_user(conn, "ann") == (1, "ann", "ann@x.io")
    assert find_user(conn, "o'brien") == (2, "o'brien", "ob@x.io")  # quotes are fine
    print("find_user('o\\'brien')   ->", find_user(conn, "o'brien"))
    assert find_user(conn, "nobody") is None

    statements = []
    conn.set_trace_callback(statements.append)
    for rejected in ("", None, 123, b"ann", ["ann"]):
        assert find_user(conn, rejected) is None, repr(rejected)
    assert statements == [], "empty / non-string usernames must not reach the database"
    conn.set_trace_callback(None)
    print("empty / non-string      -> None (no query run)")

    for attack in ("' OR '1'='1", "ann' --", "x'; DROP TABLE users; --"):
        assert find_user(conn, attack) is None, attack
    assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 3, "table untouched"
    print("injection attempts      -> None (table untouched)")

    assert count_users(conn, "ann") == 1 and count_users(conn, "o'brien") == 1 and count_users(conn, "zed") == 0
    print("\nTask 13: all checks passed")
