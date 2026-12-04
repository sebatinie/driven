"""Module 8 / Q16 demo.  Run:  python run_demo.py   (in-memory SQLite, nothing written to disk)"""
from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from task16app.models import Base, Comment, Post, User
from task16app.queries import get_comments_for_post, get_posts_by_user

engine = create_engine("sqlite:///:memory:")
Base.metadata.create_all(engine)
session = sessionmaker(bind=engine)()

ann, bob = User(username="ann", email="ann@x.io"), User(username="bob", email="bob@x.io")
session.add_all([ann, bob])
session.flush()

old = Post(title="Old post", content="...", user_id=ann.id, created_at=datetime(2024, 1, 1))
new = Post(title="New post", content="...", user_id=ann.id, created_at=datetime(2024, 6, 1))
other = Post(title="Bob's post", content="...", user_id=bob.id, created_at=datetime(2024, 3, 1))
session.add_all([old, new, other])
session.flush()
session.add_all(
    [
        Comment(text="first!", post_id=old.id, user_id=bob.id, created_at=datetime(2024, 1, 2)),
        Comment(text="nice", post_id=old.id, user_id=ann.id, created_at=datetime(2024, 1, 3)),
        Comment(text="hello", post_id=other.id, user_id=ann.id, created_at=datetime(2024, 3, 2)),
    ]
)
session.commit()

comments = get_comments_for_post(session, old.id)
for c in comments:
    print("comment:", c["username"], "-", c["text"])
assert [(c["username"], c["text"]) for c in comments] == [("bob", "first!"), ("ann", "nice")]
assert get_comments_for_post(session, 9999) == []

posts = get_posts_by_user(session, ann.id)
for p in posts:
    print("post   :", p["title"], "| comments:", p["comment_count"], "|", p["created_at"])
assert [(p["title"], p["comment_count"]) for p in posts] == [("New post", 0), ("Old post", 2)]
assert get_posts_by_user(session, 9999) == []

print("\nQ16: all checks passed")
