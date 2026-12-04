"""
Module 8 - Q2: fetch_high_spending_users(session, threshold)

Original problem: session.query(User).all() loads EVERY row as a full ORM object (millions of
objects in memory), then filters and sorts in Python.

Fix: let the database do the work, fetch ONE column, stream the rows.
  * WHERE total_spending > :threshold   -> filtering happens in SQL (can use an index)
  * ORDER BY id                         -> sorting happens in SQL (primary key = already ordered)
  * select(User.id)                     -> plain ints instead of ORM objects
  * yield_per(10_000)                   -> rows are streamed in chunks, never all buffered at once
  * ONE query in total

Tip for huge tables: CREATE INDEX ix_users_total_spending ON users (total_spending, id).

Run:  python task2.py
"""
from sqlalchemy import Column, Integer, String, create_engine, select
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    total_spending = Column(Integer, nullable=False, default=0)


def fetch_high_spending_users(session, threshold):
    stmt = (
        select(User.id)
        .where(User.total_spending > threshold)
        .order_by(User.id)
        .execution_options(yield_per=10_000)
    )
    return list(session.scalars(stmt))


if __name__ == "__main__":
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()

    session.add_all(User(id=i, name=f"user{i}", total_spending=i * 10) for i in range(1, 20001))
    session.commit()

    result = fetch_high_spending_users(session, 199_900)
    print("users spending more than 199900:", result)
    assert result == list(range(19_991, 20_001))  # strictly greater than the threshold
    assert result == sorted(result)
    assert fetch_high_spending_users(session, 10**9) == []
    assert len(fetch_high_spending_users(session, -1)) == 20_000
    print("\nTask 2: all checks passed (20,000 rows, streamed)")
