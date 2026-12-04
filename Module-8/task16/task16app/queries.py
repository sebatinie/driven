from sqlalchemy import func, select

from .models import Comment, Post, User


def get_comments_for_post(session, post_id):
    """All comments of a post with the commenter's username - ONE query (JOIN), oldest first."""
    stmt = (
        select(Comment.id, Comment.text, Comment.created_at, User.username)
        .join(User, User.id == Comment.user_id)
        .where(Comment.post_id == post_id)
        .order_by(Comment.created_at, Comment.id)
    )
    return [
        {"id": r.id, "text": r.text, "username": r.username, "created_at": r.created_at}
        for r in session.execute(stmt)
    ]


def get_posts_by_user(session, user_id):
    """A user's posts, newest first, each with its comment count - ONE query.

    LEFT OUTER JOIN keeps posts that have no comments (count 0); GROUP BY collapses the join rows.
    """
    comment_count = func.count(Comment.id).label("comment_count")
    stmt = (
        select(Post.id, Post.title, Post.content, Post.created_at, comment_count)
        .outerjoin(Comment, Comment.post_id == Post.id)
        .where(Post.user_id == user_id)
        .group_by(Post.id, Post.title, Post.content, Post.created_at)
        .order_by(Post.created_at.desc(), Post.id.desc())
    )
    return [
        {
            "id": r.id,
            "title": r.title,
            "content": r.content,
            "created_at": r.created_at,
            "comment_count": r.comment_count,
        }
        for r in session.execute(stmt)
    ]
