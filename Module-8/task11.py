"""
Module 8 - Q11: idempotent migration - add nullable products.description VARCHAR(100)

  * validates that the "products" table exists (clear error if not)
  * skips quietly when the column already exists -> safe to run many times
  * if adding the column fails, cleans up any half-applied change and re-raises so Alembic marks
    the migration as failed (on databases with transactional DDL, e.g. PostgreSQL, Alembic's own
    transaction rolls back too)
  * downgrade is idempotent as well

Requires SQLAlchemy + Alembic.  Run:  python task11.py
"""
import logging

import sqlalchemy as sa
from alembic import op

revision = "004_add_products_description"
down_revision = None
branch_labels = None
depends_on = None

TABLE = "products"
COLUMN = "description"
logger = logging.getLogger("alembic.runtime.migration")


def _columns(inspector):
    return {col["name"] for col in inspector.get_columns(TABLE)}


def upgrade():
    inspector = sa.inspect(op.get_bind())

    if not inspector.has_table(TABLE):
        raise RuntimeError(f"Cannot migrate: table '{TABLE}' does not exist")

    if COLUMN in _columns(inspector):
        logger.info("Column %s.%s already exists - nothing to do", TABLE, COLUMN)
        return

    try:
        op.add_column(TABLE, sa.Column(COLUMN, sa.String(100), nullable=True))
    except Exception:
        logger.exception("Failed to add %s.%s", TABLE, COLUMN)
        # Best-effort cleanup for databases without transactional DDL (MySQL, SQLite)
        if COLUMN in _columns(sa.inspect(op.get_bind())):
            with op.batch_alter_table(TABLE) as batch_op:
                batch_op.drop_column(COLUMN)
        raise


def downgrade():
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table(TABLE) or COLUMN not in _columns(inspector):
        logger.info("Nothing to drop: %s.%s is already absent", TABLE, COLUMN)
        return

    with op.batch_alter_table(TABLE) as batch_op:
        batch_op.drop_column(COLUMN)


# ------------------------------------------------------------------ demo
if __name__ == "__main__":
    from unittest import mock

    from _migration_runner import column_names, execute, run, sqlite_connection

    with sqlite_connection() as conn:
        # missing table -> clear error
        try:
            run(conn, upgrade)
        except RuntimeError as exc:
            print("missing table      ->", exc)
        else:
            raise AssertionError("expected RuntimeError")

        execute(conn, "CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT)")
        execute(conn, "INSERT INTO products (id, name) VALUES (1, 'bolt')")

        run(conn, upgrade)
        print("after 1st upgrade  :", column_names(conn, "products"))
        assert "description" in column_names(conn, "products")

        run(conn, upgrade)  # second run: no error, no change
        run(conn, upgrade)
        assert column_names(conn, "products").count("description") == 1
        print("re-running upgrade : no error (idempotent)")

        run(conn, downgrade)
        run(conn, downgrade)  # also idempotent
        assert "description" not in column_names(conn, "products")
        assert execute(conn, "SELECT name FROM products").scalar() == "bolt", "data kept"
        print("after downgrade x2 :", column_names(conn, "products"))

        # simulate a failure while adding the column
        with mock.patch.object(op, "add_column", side_effect=RuntimeError("boom")):
            try:
                run(conn, upgrade)
            except RuntimeError as exc:
                print("simulated failure  -> re-raised:", exc)
            else:
                raise AssertionError("expected the failure to propagate")
        assert "description" not in column_names(conn, "products")
    print("\nTask 11: all checks passed")
