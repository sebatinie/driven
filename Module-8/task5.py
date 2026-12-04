"""
Module 8 - Q5: split users.name into first_name / last_name (fixed migration)

Bugs in the original:
  1. `text` was never imported (NameError) -> use sa.text.
  2. The SELECT cursor was iterated while UPDATEs ran on the same connection. Fetch all rows first
     (.fetchall()) so the cursor is fully consumed.
  3. split(' ') + names[1] threw away everything after the 2nd word ("Mary Jane Watson" lost
     "Watson"). split(' ', 1) keeps the rest as last_name.
  4. NULL names crashed (`None.split`). They now just get updated_at.
  5. downgrade() re-created `name` EMPTY and dropped the data. It now rebuilds name from
     first_name + last_name before dropping the new columns.
  6. Dropping columns is done through batch_alter_table so it also works on SQLite.
  7. Row-by-row updates are fine for a demo; for millions of rows do this in batches or with a
     dialect-specific single UPDATE.

Requires SQLAlchemy + Alembic.  Run:  python task5.py
"""
import sqlalchemy as sa
from alembic import op

revision = "002_split_user_name"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("first_name", sa.String(50)))
    op.add_column("users", sa.Column("last_name", sa.String(50)))
    op.add_column("users", sa.Column("updated_at", sa.DateTime()))

    connection = op.get_bind()
    rows = connection.execute(sa.text("SELECT id, name, created_at FROM users")).fetchall()

    for user_id, full_name, created_at in rows:
        if full_name and full_name.strip():
            first_name, _, last_name = full_name.strip().partition(" ")
            last_name = last_name.strip()
        else:
            first_name = last_name = None

        connection.execute(
            sa.text(
                "UPDATE users SET first_name = :fn, last_name = :ln, updated_at = :ua WHERE id = :id"
            ),
            {"fn": first_name, "ln": last_name, "ua": created_at, "id": user_id},
        )

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("name")


def downgrade():
    op.add_column("users", sa.Column("name", sa.String(100)))

    connection = op.get_bind()
    rows = connection.execute(sa.text("SELECT id, first_name, last_name FROM users")).fetchall()
    for user_id, first_name, last_name in rows:
        full_name = " ".join(part for part in (first_name, last_name) if part) or None
        connection.execute(sa.text("UPDATE users SET name = :n WHERE id = :id"), {"n": full_name, "id": user_id})

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("first_name")
        batch_op.drop_column("last_name")
        batch_op.drop_column("updated_at")


# ------------------------------------------------------------------ demo
if __name__ == "__main__":
    from _migration_runner import column_names, execute, run, sqlite_connection

    with sqlite_connection() as conn:
        execute(conn, "CREATE TABLE users (id INTEGER PRIMARY KEY, name VARCHAR(100), email VARCHAR(100), created_at DATETIME)")
        execute(
            conn,
            "INSERT INTO users (id, name, email, created_at) VALUES "
            "(1, 'Ada Lovelace', 'ada@x.io', '2020-01-01 10:00:00'),"
            "(2, 'Cher', 'cher@x.io', '2021-02-02 11:00:00'),"
            "(3, 'Mary Jane Watson', 'mj@x.io', '2022-03-03 12:00:00'),"
            "(4, NULL, 'anon@x.io', '2023-04-04 13:00:00')",
        )

        run(conn, upgrade)
        cols = column_names(conn, "users")
        print("columns after upgrade:", cols)
        assert "name" not in cols and {"first_name", "last_name", "updated_at"} <= set(cols)
        rows = [tuple(r) for r in execute(conn, "SELECT id, first_name, last_name, updated_at, created_at FROM users ORDER BY id")]
        for r in rows:
            print(r)
        assert rows[0][1:3] == ("Ada", "Lovelace")
        assert rows[1][1:3] == ("Cher", "")
        assert rows[2][1:3] == ("Mary", "Jane Watson")
        assert rows[3][1:3] == (None, None)
        assert all(r[3] == r[4] for r in rows), "updated_at must equal created_at"

        run(conn, downgrade)
        restored = [tuple(r) for r in execute(conn, "SELECT id, name FROM users ORDER BY id")]
        print("names after downgrade:", restored)
        assert restored == [(1, "Ada Lovelace"), (2, "Cher"), (3, "Mary Jane Watson"), (4, None)]
        assert "first_name" not in column_names(conn, "users")
    print("\nTask 5: all checks passed")
