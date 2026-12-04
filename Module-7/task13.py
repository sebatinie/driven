"""
Module 7 - Q13: parse_bearer_token(header)

"Bearer <token>" (scheme case-insensitive, one space after the scheme). Returns the stripped token,
or None if the header is missing/empty, uses another scheme, has no token, or the token itself
contains whitespace.

Run:  python task13.py
"""


def parse_bearer_token(header):
    if not header or not isinstance(header, str):
        return None

    scheme, separator, rest = header.partition(" ")
    if not separator or scheme.lower() != "bearer":
        return None

    token = rest.strip()
    if not token or any(ch.isspace() for ch in token):
        return None
    return token


if __name__ == "__main__":
    checks = [
        ("Bearer abc123", "abc123"),
        ("bearer abc123", "abc123"),
        ("BEARER abc123", "abc123"),
        ("Bearer    abc123   ", "abc123"),
        (None, None),
        ("", None),
        ("Bearer", None),
        ("Bearer ", None),
        ("Bearer    ", None),
        ("Basic abc123", None),
        ("Bearerabc123", None),
        ("Bearer abc 123", None),
        ("abc123", None),
        (123, None),
    ]
    for header, want in checks:
        got = parse_bearer_token(header)
        print(f"{header!r:22} -> {got!r}")
        assert got == want
    print("\nTask 13: all checks passed")
