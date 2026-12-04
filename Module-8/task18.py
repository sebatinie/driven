"""
Module 8 - Q18: add an indexed column with Alembic batch operations

upgrade_with_batch(table_name, column_name, column_type)
    ONE batch_alter_table block: add the (nullable) column, then create the index as a separate
    step inside that same batch context.
downgrade_with_batch(table_name, column_name)
    drop the index, then the column, in one batch block.

Why this reduces locking / work:
  * the column is added NULLABLE with no default -> no table rewrite and no row-by-row fill
    (back-fill it later in small batches if needed);
  * add + index happen in ONE batch operation, so SQLite/other batch-mode backends copy the table
    once instead of twice.

Honest caveats:
  * batch_alter_table is mainly a *portability* tool (it makes SQLite - which lacks most ALTERs -
    work by "move and copy"). On PostgreSQL the batch block simply emits normal ALTER/CREATE INDEX.
  * For a truly lock-light index on a huge PostgreSQL table use
        op.create_index(name, table, [col], postgresql_concurrently=True)
    inside `with op.get_context().autocommit_block():` (CREATE INDEX CONCURRENTLY cannot run inside
    a transaction). It is shown in `create_index_concurrently_postgres` below.

Requires SQLAlchemy + Alembic.  Run:  python task18.py
"""
import sqlalchemy as sa
from alembic import op


def _index_name(table_name, column_name):
    return f"ix_{table_name}_{column_name}"


def upgrade_with_batch(table_name, column_name, column_type):
    with op.batch_alter_table(table_name) as batch_op:
        batch_op.add_column(sa.Column(column_name, column_type, nullable=True))
        batch_op.create_index(_index_name(table_name, column_name), [column_name])


def downgrade_with_batch(table_name, column_name):
    with op.batch_alter_table(table_name) as batch_op:
        batch_op.drop_index(_index_name(table_name, column_name))
        batch_op.drop_column(column_name)


def create_index_concurrently_postgres(table_name, column_name):
    """PostgreSQL-only alternative for very large tables (not run by the demo)."""
    with op.get_context().autocommit_block():
        op.create_index(
            _index_name(table_name, column_name),
            table_name,
            [column_name],
            postgresql_concurrently=True,
        )


# ------------------------------------------------------------------ demo
if __name__ == "__main__":
    from _migration_runner import column_names, execute, index_names, run, sqlite_connection

    with sqlite_connection() as conn:
        execute(conn, "CREATE TABLE events (id INTEGER PRIMARY KEY, name TEXT)")
        execute(conn, "INSERT INTO events (id, name) VALUES (1, 'a'), (2, 'b')")

        run(conn, upgrade_with_batch, "events", "category", sa.String(30))
        print("after upgrade  :", column_names(conn, "events"), index_names(conn, "events"))
        assert "category" in column_names(conn, "events")
        assert "ix_events_category" in index_names(conn, "events")
        assert execute(conn, "SELECT COUNT(*) FROM events").scalar() == 2, "existing rows preserved"
        assert execute(conn, "SELECT category FROM events WHERE id = 1").scalar() is None

        run(conn, downgrade_with_batch, "events", "category")
        print("after downgrade:", column_names(conn, "events"), index_names(conn, "events"))
        assert column_names(conn, "events") == ["id", "name"]
        assert index_names(conn, "events") == []
        assert execute(conn, "SELECT COUNT(*) FROM events").scalar() == 2
    print("\nTask 18: all checks passed")
