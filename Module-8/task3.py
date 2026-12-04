"""
Module 8 - Q3: Alembic migration - denormalised users.user_post_count

upgrade():  add column (NOT NULL, default 0)  ->  back-fill from posts  ->  index
downgrade(): drop index  ->  drop column     (exact reverse order)

Order matters: the column must exist before it is populated, and the index is created AFTER the
back-fill so the database does not have to maintain it while millions of rows are updated.
The back-fill is one set-based UPDATE with a correlated sub-query (no Python loop).

Keep the counter in sync afterwards with application code or triggers (not part of this migration).

Requires SQLAlchemy + Alembic.  Run:  python task3.py
"""
import sqlalchemy as sa
from alembic import op

revision = "001_add_user_post_count"
down_revision = None
branch_labels = None
depends_on = None

INDEX_NAME = "ix_users_user_post_count"


def upgrade():
    # 1. schema change - the constant server_default fills existing rows with 0 immediately
    op.add_column(
        "users",
        sa.Column("user_post_count", sa.Integer(), nullable=False, server_default="0"),
    )

    # 2. data population, using the same connection/transaction as the schema change
    connection = op.get_bind()
    connection.execute(
        sa.text(
            "UPDATE users SET user_post_count = "
            "(SELECT COUNT(*) FROM posts WHERE posts.user_id = users.id)"
        )
    )

    # 3. index for fast "top authors" / filtering queries
    op.create_index(INDEX_NAME, "users", ["user_post_count"])


def downgrade():
    # batch_alter_table lets SQLite (which cannot drop indexed columns) do this too
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_index(INDEX_NAME)
        batch_op.drop_column("user_post_count")


# ------------------------------------------------------------------ demo
if __name__ == "__main__":
    from _migration_runner import column_names, execute, index_names, run, sqlite_connection

    with sqlite_connection() as conn:
        execute(conn, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
        execute(conn, "CREATE TABLE posts (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), title TEXT)")
        execute(conn, "CREATE TABLE comments (id INTEGER PRIMARY KEY, post_id INTEGER REFERENCES posts(id))")
        execute(conn, "INSERT INTO users (id, name) VALUES (1,'ann'), (2,'bob'), (3,'cy')")
        execute(conn, "INSERT INTO posts (user_id, title) VALUES (1,'a'), (1,'b'), (3,'c')")

        run(conn, upgrade)
        rows = execute(conn, "SELECT id, user_post_count FROM users ORDER BY id").all()
        print("after upgrade :", [tuple(r) for r in rows], "| index:", INDEX_NAME in index_names(conn, "users"))
        assert [tuple(r) for r in rows] == [(1, 2), (2, 0), (3, 1)]
        assert INDEX_NAME in index_names(conn, "users")

        execute(conn, "INSERT INTO users (id, name) VALUES (4, 'new')")  # default 0 for new rows
        assert execute(conn, "SELECT user_post_count FROM users WHERE id = 4").scalar() == 0

        run(conn, downgrade)
        print("after downgrade:", column_names(conn, "users"))
        assert column_names(conn, "users") == ["id", "name"]
        assert INDEX_NAME not in index_names(conn, "users")
    print("\nTask 3: all checks passed")
