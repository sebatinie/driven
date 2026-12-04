"""
Module 8 - Q9: fixed migration - users.last_modified (auto-updating timestamp)

Bugs in the original:
  1. `alter_column(...)` was called bare -> NameError. It must be op.alter_column (here inside
     op.batch_alter_table, because SQLite cannot ALTER a column in place).
  2. The column had no default, so NEW INSERTS got NULL (and the later NOT NULL would reject them).
     A server_default = now() fixes inserts.
  3. A default alone never UPDATES the value. "Automatically updates whenever a record changes"
     needs a database mechanism:  MySQL -> ON UPDATE CURRENT_TIMESTAMP,
     PostgreSQL / SQLite -> a BEFORE/AFTER UPDATE trigger (created below, per dialect).
     (SQLAlchemy's `onupdate=` only works for ORM updates, not raw SQL, so it is not enough.)
  4. NOT NULL was applied while NULL values could still exist; we add the column nullable,
     back-fill (created_at, falling back to now), and only THEN make it NOT NULL.
  5. downgrade() dropped the column but left the trigger/function behind.
  6. Unused `datetime` import removed.

Tested here on SQLite. The PostgreSQL and MySQL branches follow the documented syntax but are not
exercised by this demo.

Requires SQLAlchemy + Alembic.  Run:  python task9.py
"""
import sqlalchemy as sa
from alembic import op

revision = "003_add_last_modified"
down_revision = None
branch_labels = None
depends_on = None

TRIGGER = "trg_users_last_modified"


def _dialect():
    return op.get_bind().dialect.name


def upgrade():
    # 1. add as NULLable first (SQLite cannot add a NOT NULL column with a non-constant default)
    op.add_column("users", sa.Column("last_modified", sa.DateTime(), nullable=True))

    # 2. initial population for existing rows
    op.execute("UPDATE users SET last_modified = created_at")
    op.execute("UPDATE users SET last_modified = CURRENT_TIMESTAMP WHERE last_modified IS NULL")

    # 3. now it is safe to forbid NULLs and give new rows a default
    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column(
            "last_modified",
            existing_type=sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
        )

    # 4. make the value follow every UPDATE
    dialect = _dialect()
    if dialect == "sqlite":
        op.execute(
            f"""
            CREATE TRIGGER {TRIGGER} AFTER UPDATE ON users
            FOR EACH ROW WHEN NEW.last_modified IS OLD.last_modified
            BEGIN
                UPDATE users SET last_modified = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END
            """
        )
    elif dialect == "postgresql":
        op.execute(
            """
            CREATE OR REPLACE FUNCTION users_set_last_modified() RETURNS trigger AS $$
            BEGIN
                NEW.last_modified = now();
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql
            """
        )
        op.execute(
            f"CREATE TRIGGER {TRIGGER} BEFORE UPDATE ON users "
            "FOR EACH ROW EXECUTE FUNCTION users_set_last_modified()"
        )
    elif dialect in ("mysql", "mariadb"):
        op.execute(
            "ALTER TABLE users MODIFY last_modified DATETIME NOT NULL "
            "DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"
        )


def downgrade():
    dialect = _dialect()
    if dialect in ("sqlite", "postgresql"):
        op.execute(f"DROP TRIGGER IF EXISTS {TRIGGER}" + (" ON users" if dialect == "postgresql" else ""))
    if dialect == "postgresql":
        op.execute("DROP FUNCTION IF EXISTS users_set_last_modified()")

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("last_modified")


# ------------------------------------------------------------------ demo
if __name__ == "__main__":
    from _migration_runner import column_names, execute, run, sqlite_connection

    with sqlite_connection() as conn:
        execute(conn, "CREATE TABLE users (id INTEGER PRIMARY KEY, email VARCHAR(100), created_at DATETIME)")
        execute(conn, "INSERT INTO users (id, email, created_at) VALUES (1, 'a@x.io', '2020-01-01 00:00:00'), (2, 'b@x.io', NULL)")

        run(conn, upgrade)
        rows = {r[0]: r[1] for r in execute(conn, "SELECT id, last_modified FROM users")}
        print("initial population :", rows)
        assert rows[1] == "2020-01-01 00:00:00"
        assert rows[2] is not None, "NULL created_at falls back to now"

        execute(conn, "INSERT INTO users (id, email, created_at) VALUES (3, 'c@x.io', '2020-01-01 00:00:00')")
        inserted = execute(conn, "SELECT last_modified FROM users WHERE id = 3").scalar()
        print("new insert default :", inserted)
        assert inserted and inserted > "2024"

        execute(conn, "UPDATE users SET email = 'changed@x.io' WHERE id = 1")
        updated = execute(conn, "SELECT last_modified FROM users WHERE id = 1").scalar()
        print("after UPDATE       :", updated)
        assert updated > "2024", "trigger must refresh last_modified on update"

        run(conn, downgrade)
        assert "last_modified" not in column_names(conn, "users")
        print("after downgrade    :", column_names(conn, "users"))
    print("\nTask 9: all checks passed")
