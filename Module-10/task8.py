"""
Module 10 - Q8: fix build_filters(filters)

Bugs in the original:
  1. SQL INJECTION: the VALUE was formatted straight into the SQL: f"{column} = '{value}'".
     A value like  x' OR '1'='1  changed the query. Values must go through placeholders (%s) and
     be returned in `params`.
  2. `params` was created but never filled, so the caller received an empty list.
Kept: the allow-list check. Column NAMES cannot be parameterised in SQL, so the only safe way to
put one in the query text is to accept it from a fixed allow-list (which is what ALLOWED_COLUMNS
does). Keys are checked before values, so an unknown column raises even when its value is None.

For {"status": "paid", "customer": "O'Brien"} it returns
    ("status = %s AND customer = %s", ["paid", "O'Brien"])

Run:  python task8.py
"""
import sqlite3

ALLOWED_COLUMNS = {"status", "customer", "region", "created_at"}


def build_filters(filters):
    clauses = []
    params = []

    for column, value in filters.items():
        if column not in ALLOWED_COLUMNS:
            raise ValueError(f"Unknown filter: {column}")
        if value is None:
            continue
        clauses.append(f"{column} = %s")
        params.append(value)

    where = " AND ".join(clauses)
    return where, params


if __name__ == "__main__":
    result = build_filters({"status": "paid", "customer": "O'Brien"})
    print(result)
    assert result == ("status = %s AND customer = %s", ["paid", "O'Brien"])  # the question's example

    assert build_filters({"status": "paid", "region": None}) == ("status = %s", ["paid"])  # None skipped
    assert build_filters({"region": None}) == ("", [])
    assert build_filters({}) == ("", [])

    try:
        build_filters({"status; DROP TABLE orders": "x"})
    except ValueError as exc:
        print("unknown column          ->", exc)
    else:
        raise AssertionError("expected ValueError")
    try:
        build_filters({"password": None})  # unknown even though its value is None
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")

    # End-to-end proof with a real database (sqlite3 uses ? instead of %s, so swap the placeholder).
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, status TEXT, customer TEXT)")
    conn.executemany(
        "INSERT INTO orders (status, customer) VALUES (?, ?)",
        [("paid", "O'Brien"), ("paid", "Ann"), ("pending", "O'Brien")],
    )
    where, params = build_filters({"status": "paid", "customer": "O'Brien"})
    rows = conn.execute("SELECT id FROM orders WHERE " + where.replace("%s", "?"), params).fetchall()
    assert rows == [(1,)]

    where, params = build_filters({"status": "x' OR '1'='1"})  # classic injection attempt
    assert conn.execute("SELECT id FROM orders WHERE " + where.replace("%s", "?"), params).fetchall() == []
    print("injection attempt       -> no rows (value was bound, not interpolated)")
    print("\nTask 8: all checks passed")
