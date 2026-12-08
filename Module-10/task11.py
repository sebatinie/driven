"""
Module 10 - Q11: fix find_users_by_domain(conn, domain)

Bugs in the original:
  1. SQL INJECTION: the LIKE pattern was concatenated into the SQL text. It is now a bound parameter.
  2. LIKE wildcards were only half-escaped: `%` was handled (with a garbled replacement string)
     but `_` was not, so "exam_le.com" matched "examXle.com". The escape character itself must be
     escaped too, otherwise a domain containing a backslash breaks the pattern.
     Escape order matters: backslash FIRST, then % and _.
  3. The ESCAPE clause contained a mangled literal; it is now ESCAPE '\\' (one backslash).
Behaviour: matches e-mails whose domain part is EXACTLY `domain` (pattern "%@<escaped domain>");
SQLite's LIKE is case-insensitive for ASCII, which suits domains. A non-string or empty domain
returns no users. count_users_by_domain now uses COUNT(*) instead of fetching every row, and
domain_exists stops at the first match.

Run:  python task11.py
"""
import sqlite3


def _like_pattern(domain):
    escaped = domain.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return "%@" + escaped


def _valid(domain):
    return isinstance(domain, str) and domain != ""


def find_users_by_domain(conn, domain):
    if not _valid(domain):
        return []
    cursor = conn.execute(
        "SELECT id, email FROM users WHERE email LIKE ? ESCAPE '\\' ORDER BY id",
        (_like_pattern(domain),),
    )
    return cursor.fetchall()


def count_users_by_domain(conn, domain):
    if not _valid(domain):
        return 0
    cursor = conn.execute(
        "SELECT COUNT(*) FROM users WHERE email LIKE ? ESCAPE '\\'",
        (_like_pattern(domain),),
    )
    return cursor.fetchone()[0]


def domain_exists(conn, domain):
    if not _valid(domain):
        return False
    cursor = conn.execute(
        "SELECT 1 FROM users WHERE email LIKE ? ESCAPE '\\' LIMIT 1",
        (_like_pattern(domain),),
    )
    return cursor.fetchone() is not None


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    emails = [
        "ann@example.com",
        "bob@example.com",
        "cy@sub.example.com",
        "dee@exampleXcom",
        "eve@exam_le.com",
        "fay@examXle.com",
        "gus@100%.com",
        "hal@1000.com",
        "ivy@back\\slash.com",
        "jon@other.org",
    ]
    conn.executemany("INSERT INTO users (email) VALUES (?)", [(e,) for e in emails])

    def ids(domain):
        return [row[0] for row in find_users_by_domain(conn, domain)]

    assert find_users_by_domain(conn, "example.com") == [(1, "ann@example.com"), (2, "bob@example.com")]
    print("example.com             ->", find_users_by_domain(conn, "example.com"))
    assert ids("EXAMPLE.COM") == [1, 2], "ASCII case-insensitive"

    assert ids("example.com") == [1, 2], "'.' is not a wildcard in LIKE; sub-domains don't match"
    assert ids("exam_le.com") == [5], "_ must be literal: examXle.com (id 6) must NOT match"
    assert ids("100%.com") == [7], "% must be literal: 1000.com (id 8) must NOT match"
    assert ids("back\\slash.com") == [9], "a backslash in the domain is literal too"
    print("% and _ are literal     -> exam_le.com:", ids("exam_le.com"), "| 100%.com:", ids("100%.com"))

    assert ids("x' OR '1'='1") == [] and ids("%") == [] and ids("_") == []
    assert find_users_by_domain(conn, "") == [] and find_users_by_domain(conn, None) == []
    assert find_users_by_domain(conn, 123) == []
    print("injection / wildcard-only / empty / non-string domains -> []")

    assert count_users_by_domain(conn, "example.com") == 2
    assert count_users_by_domain(conn, "nope.net") == 0
    assert domain_exists(conn, "other.org") is True
    assert domain_exists(conn, "nope.net") is False
    assert domain_exists(conn, "%") is False
    print("\nTask 11: all checks passed")
