"""
Module 8 - Q12: (user_id, user_name, total_spending) sorted by spending DESC

Two implementations, same result:

  get_users_with_spending()          <- recommended: ONE aggregate query (LEFT JOIN + SUM + GROUP BY).
                                        The database sums millions of orders and returns only one
                                        row per user - nothing heavy is loaded into Python.
  get_users_with_spending_eager()    <- the "relationship loading" variant the question mentions:
                                        selectinload() fetches all orders in ONE extra
                                        `WHERE user_id IN (...)` query (2 queries total, no N+1) but
                                        materialises every Order object in memory.

Users without orders get a total of 0.0. Ties are broken by user id so the order is deterministic.

Run:  python task12.py
"""
from sqlalchemy import Column, Float, ForeignKey, Integer, String, create_engine, func, select
from sqlalchemy.orm import declarative_base, relationship, selectinload, sessionmaker

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    orders = relationship("Order", back_populates="user")


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float)
    user = relationship("User", back_populates="orders")


def get_users_with_spending(session):
    total = func.coalesce(func.sum(Order.amount), 0.0).label("total_spending")
    stmt = (
        select(User.id, User.name, total)
        .outerjoin(Order, Order.user_id == User.id)
        .group_by(User.id, User.name)
        .order_by(total.desc(), User.id)
    )
    return [(row.id, row.name, float(row.total_spending)) for row in session.execute(stmt)]


def get_users_with_spending_eager(session):
    users = session.scalars(select(User).options(selectinload(User.orders))).all()
    rows = [(u.id, u.name, float(sum(o.amount or 0.0 for o in u.orders))) for u in users]
    return sorted(rows, key=lambda r: (-r[2], r[0]))


if __name__ == "__main__":
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()

    session.add_all([User(id=1, name="Ann"), User(id=2, name="Bob"), User(id=3, name="Cy"), User(id=4, name="Di")])
    session.add_all(
        [
            Order(user_id=1, amount=10.0),
            Order(user_id=1, amount=15.5),
            Order(user_id=2, amount=100.0),
            Order(user_id=3, amount=25.5),
            Order(user_id=3, amount=None),  # NULL amounts are ignored
        ]
    )  # Di has no orders
    session.commit()

    expected = [(2, "Bob", 100.0), (1, "Ann", 25.5), (3, "Cy", 25.5), (4, "Di", 0.0)]
    aggregate = get_users_with_spending(session)
    eager = get_users_with_spending_eager(session)
    print("aggregate:", aggregate)
    print("eager    :", eager)
    assert aggregate == expected
    assert eager == expected
    print("\nTask 12: all checks passed")
