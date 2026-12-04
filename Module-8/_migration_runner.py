"""Helpers shared by the migration tasks (not a task itself).

Alembic normally runs migration scripts through `alembic upgrade head`. To let every migration file
in this module run on its own, we execute upgrade()/downgrade() inside an Alembic Operations
context bound to an in-memory SQLite connection. The `upgrade()` / `downgrade()` functions in each
task file are written exactly as they would appear in `alembic/versions/<rev>_<name>.py`, so you can
copy them there unchanged.
"""
from contextlib import contextmanager

from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text


@contextmanager
def sqlite_connection():
    """Yield a connection to a fresh in-memory SQLite database."""
    engine = create_engine("sqlite://")
    with engine.connect() as conn:
        yield conn
        conn.commit()


def run(conn, migration_function, *args, **kwargs):
    """Run an upgrade()/downgrade() function with `alembic.op` bound to `conn`."""
    context = MigrationContext.configure(conn)
    with Operations.context(context):
        result = migration_function(*args, **kwargs)
    conn.commit()
    return result


def execute(conn, sql, params=None):
    return conn.execute(text(sql), params or {})


def column_names(conn, table):
    return [c["name"] for c in inspect(conn).get_columns(table)]


def index_names(conn, table):
    return [i["name"] for i in inspect(conn).get_indexes(table)]
