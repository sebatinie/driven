"""
Module 8 - Q8: posts by user with comment counts in ONE query (no N+1)

Run:  python task8.py
"""
from sqlalchemy import Column, ForeignKey, Integer, String, create_engine, func, select
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String)
    posts = relationship("Post", back_populates="user")


class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    content = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="posts")
    comments = relationship("Comment", back_populates="post")


class Comment(Base):
    __tablename__ = "comments"
    id = Column(Integer, primary_key=True)
    text = Column(String)
    post_id = Column(Integer, ForeignKey("posts.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    post = relationship("Post", back_populates="comments")


def get_user_posts_with_comment_counts(session, user_id):
    """LEFT OUTER JOIN + GROUP BY: posts with zero comments are kept (count 0)."""
    stmt = (
        select(Post.title, Post.content, func.count(Comment.id).label("comment_count"))
        .outerjoin(Comment, Comment.post_id == Post.id)
        .where(Post.user_id == user_id)
        .group_by(Post.id, Post.title, Post.content)
        .order_by(Post.id)
    )
    return [
        {"title": row.title, "content": row.content, "comment_count": row.comment_count}
        for row in session.execute(stmt)
    ]


if __name__ == "__main__":
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()

    session.add_all([User(id=1, name="Ann", email="a@x.io"), User(id=2, name="Bob", email="b@x.io")])
    session.add_all(
        [
            Post(id=1, title="First", content="aaa", user_id=1),
            Post(id=2, title="Second", content="bbb", user_id=1),
            Post(id=3, title="Bob's post", content="ccc", user_id=2),
        ]
    )
    session.add_all(
        [
            Comment(id=1, text="nice", post_id=1, user_id=2),
            Comment(id=2, text="+1", post_id=1, user_id=2),
            Comment(id=3, text="hi", post_id=3, user_id=1),
        ]
    )
    session.commit()

    result = get_user_posts_with_comment_counts(session, 1)
    for item in result:
        print(item)
    assert result == [
        {"title": "First", "content": "aaa", "comment_count": 2},
        {"title": "Second", "content": "bbb", "comment_count": 0},
    ]
    assert get_user_posts_with_comment_counts(session, 999) == []
    print("\nTask 8: all checks passed")
