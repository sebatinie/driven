"""
Module 8 - Q15: apply_migrations(migrations)

Bug in the original: after a migration failed (returned False or raised) the loop simply carried
on, so later migrations were still attempted - and could even be reported as "applied" after a
failure. Fix: stop at the first failure (`break`).

Pure Python - no database needed.  Run:  python task15.py
"""


def apply_migrations(migrations):
    applied = []
    failed = None

    for migration_id, upgrade_func in migrations:
        try:
            succeeded = upgrade_func()
        except Exception:
            succeeded = False

        if succeeded:
            applied.append(migration_id)
        else:
            failed = migration_id
            break  # never attempt anything after a failure

    return {"applied": applied, "failed": failed}


if __name__ == "__main__":
    calls = []

    def migration_1():
        calls.append("001")
        return True

    def migration_2():
        calls.append("002")
        return True

    def migration_3():
        calls.append("003")
        return False

    def migration_4():
        calls.append("004")
        return True

    def exploding():
        calls.append("boom")
        raise RuntimeError("db down")

    migrations = [("001", migration_1), ("002", migration_2), ("003", migration_3), ("004", migration_4)]
    result = apply_migrations(migrations)
    print(result)
    assert result == {"applied": ["001", "002"], "failed": "003"}
    assert "004" not in calls, "migrations after the failure must not run"

    calls.clear()
    assert apply_migrations([("001", migration_1), ("002", exploding), ("003", migration_3)]) == {
        "applied": ["001"],
        "failed": "002",
    }
    assert calls == ["001", "boom"]

    assert apply_migrations([("001", migration_1), ("002", migration_2)]) == {"applied": ["001", "002"], "failed": None}
    assert apply_migrations([]) == {"applied": [], "failed": None}
    print("\nTask 15: all checks passed")
