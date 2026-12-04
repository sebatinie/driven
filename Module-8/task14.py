"""
Module 8 - Q14: fixed migration - users.status + index + audit_logs back-fill

Bugs in the original:
  1. `connection.commit()` inside a migration: Alembic owns the transaction. Committing midway
     breaks atomicity (a later failure could not roll back the earlier work) and is an error in
     SQLAlchemy 2.0's migration context. Removed.
  2. One INSERT per user in a Python loop (N round-trips for N users). Replaced by a single
     set-based `INSERT ... SELECT`.
  3. `datetime.now()` used the application server's clock/timezone; the database's
     CURRENT_TIMESTAMP is used instead (consistent, and no Python import needed).
  4. downgrade() left the audit rows behind (stale references to a column that no longer exists)
     and `op.drop_index('ix_users_status')` omitted the table name (required on some backends,
     e.g. MySQL). It now deletes ONLY the rows this migration created, drops the index with its
     table, then drops the column - nothing else is touched, so no unrelated data is lost.
  5. SQLite cannot drop an indexed column directly -> batch_alter_table.
Referential integrity: audit_logs.user_id is filled from users.id only, so every row points at an
existing user.

Requires SQLAlchemy + Alembic.  Run:  python task14.py
"""
import sqlalchemy as sa
from alembic import op

revision = "005_add_user_status"
down_revision = None
branch_labels = None
depends_on = None

AUDIT_ACTION = "status_initialized"


def upgrade():
    op.add_column(
        "users",
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
    )
    op.create_index("ix_users_status", "users", ["status"])

    op.execute(
        sa.text(
            "INSERT INTO audit_logs (user_id, action, status, timestamp) "
            "SELECT id, :action, 'active', CURRENT_TIMESTAMP FROM users"
        ).bindparams(action=AUDIT_ACTION)
    )


def downgrade():
    # remove only what upgrade() added to audit_logs
    op.execute(
        sa.text("DELETE FROM audit_logs WHERE action = :action AND status = 'active'").bindparams(
            action=AUDIT_ACTION
        )
    )
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_index("ix_users_status")
        batch_op.drop_column("status")


# ------------------------------------------------------------------ demo
if __name__ == "__main__":
    from _migration_runner import column_names, execute, index_names, run, sqlite_connection

    with sqlite_connection() as conn:
        execute(conn, "CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
        execute(conn, "CREATE TABLE profiles (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id))")
        execute(
            conn,
            "CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), "
            "action TEXT, status TEXT, timestamp DATETIME)",
        )
        execute(conn, "INSERT INTO users (id, email) VALUES (1, 'a@x.io'), (2, 'b@x.io'), (3, 'c@x.io')")
        execute(conn, "INSERT INTO audit_logs (user_id, action, status, timestamp) VALUES (1, 'login', NULL, '2024-01-01 00:00:00')")

        run(conn, upgrade)
        statuses = [r[0] for r in execute(conn, "SELECT status FROM users")]
        audit = [tuple(r) for r in execute(conn, "SELECT user_id, action, status FROM audit_logs WHERE action = 'status_initialized' ORDER BY user_id")]
        print("user statuses :", statuses)
        print("audit entries :", audit)
        assert statuses == ["active"] * 3
        assert audit == [(1, "status_initialized", "active"), (2, "status_initialized", "active"), (3, "status_initialized", "active")]
        assert "ix_users_status" in index_names(conn, "users")

        run(conn, downgrade)
        remaining = [tuple(r) for r in execute(conn, "SELECT user_id, action FROM audit_logs")]
        print("after downgrade, audit_logs:", remaining)
        assert remaining == [(1, "login")], "pre-existing audit data must survive"
        assert "status" not in column_names(conn, "users")
        assert "ix_users_status" not in index_names(conn, "users")
    print("\nTask 14: all checks passed")
