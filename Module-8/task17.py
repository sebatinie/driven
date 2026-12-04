"""
Module 8 - Q17: generate_migration_script(migration_name) -> str

Returns a complete Alembic migration file that adds users.created_at (DateTime, NOT NULL,
default = current timestamp) and removes it again on downgrade.

  * NOT NULL + server_default=now() so existing rows are back-filled by the database itself.
  * Revision id: a deterministic 12-hex-char hash of the name unless `revision` is given.
  * Optional `down_revision` for chaining onto an existing migration.

The generator itself is pure Python. The demo also checks the generated SQL with Alembic's
offline mode (as_sql) for PostgreSQL if Alembic is installed.

Run:  python task17.py
"""
import ast
import hashlib
import re
from datetime import datetime, timezone

TEMPLATE = '''"""{message}

Revision ID: {revision}
Revises: {down_revision_text}
Create Date: {create_date}
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = {revision!r}
down_revision = {down_revision!r}
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "users",
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )


def downgrade():
    op.drop_column("users", "created_at")
'''


def generate_migration_script(migration_name, revision=None, down_revision=None):
    if not isinstance(migration_name, str) or not migration_name.strip():
        raise ValueError("migration_name must be a non-empty string")

    slug = re.sub(r"[^0-9a-zA-Z]+", "_", migration_name.strip()).strip("_").lower()
    if not slug:
        raise ValueError("migration_name must contain letters or digits")

    revision = revision or hashlib.sha1(slug.encode()).hexdigest()[:12]
    return TEMPLATE.format(
        message=slug.replace("_", " ").capitalize(),
        revision=revision,
        down_revision=down_revision,
        down_revision_text=down_revision or "",
        create_date=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f"),
    )


if __name__ == "__main__":
    script = generate_migration_script("add_created_at_to_users")
    print(script)

    ast.parse(script)  # the generated file must be syntactically valid Python
    assert "op.add_column(" in script and "op.drop_column(" in script
    assert "nullable=False" in script and "server_default=sa.func.now()" in script
    assert "def upgrade():" in script and "def downgrade():" in script
    assert "down_revision = None" in script
    revision = re.search(r"^revision = '([0-9a-f]{12})'", script, re.M).group(1)
    assert revision == re.search(r"^revision = '(\w+)'", generate_migration_script("add_created_at_to_users"), re.M).group(1), \
        "revision id is deterministic for the same name"

    chained = generate_migration_script("Add Created At!", revision="abc123", down_revision="prev001")
    assert "down_revision = 'prev001'" in chained and "revision = 'abc123'" in chained

    for bad in ("", "   ", "!!!", None):
        try:
            generate_migration_script(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {bad!r}")

    try:
        import io

        from alembic.migration import MigrationContext
        from alembic.operations import Operations
    except ImportError:
        print("(alembic not installed - skipped the offline SQL check)")
    else:
        namespace = {}
        exec(compile(script, "<generated migration>", "exec"), namespace)
        buffer = io.StringIO()
        context = MigrationContext.configure(dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buffer})
        with Operations.context(context):
            namespace["upgrade"]()
            namespace["downgrade"]()
        sql = buffer.getvalue()
        print("--- SQL generated for PostgreSQL ---")
        print(sql)
        assert "ADD COLUMN created_at" in sql and "DROP COLUMN created_at" in sql
    print("Task 17: all checks passed")
