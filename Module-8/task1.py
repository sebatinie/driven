"""
Module 8 - Q1: Product model + restock_product(product_id, quantity_to_add)

Requires SQLAlchemy 2.x (pip install -r requirements.txt).  Run:  python task1.py
"""
from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False, default=0)
    price = Column(Float, nullable=False, default=0.0)

    def __repr__(self):
        return f"Product(id={self.id}, name={self.name!r}, quantity={self.quantity}, price={self.price})"


# The question says a global `session` already exists. Created here so the file runs on its own.
engine = create_engine("sqlite:///:memory:")
Base.metadata.create_all(engine)
session = sessionmaker(bind=engine)()


def restock_product(product_id, quantity_to_add):
    """Add stock to a product. True if updated, False if no product has that id."""
    product = session.get(Product, product_id, with_for_update=True)  # row lock on DBs that support it
    if product is None:
        return False

    try:
        product.quantity = (product.quantity or 0) + quantity_to_add
        session.commit()
    except Exception:
        session.rollback()  # leave the session usable if the commit fails
        raise
    return True


if __name__ == "__main__":
    session.add_all([Product(id=1, name="Widget", quantity=10, price=2.5), Product(id=2, name="Gadget", quantity=0, price=9.99)])
    session.commit()

    assert restock_product(1, 5) is True
    assert session.get(Product, 1).quantity == 15
    print("restock_product(1, 5)   ->", True, "|", session.get(Product, 1))

    assert restock_product(2, 20) is True and session.get(Product, 2).quantity == 20
    assert restock_product(999, 5) is False
    print("restock_product(999, 5) ->", False, "(product not found)")

    session.expire_all()  # force a re-read from the database to prove the change was persisted
    assert session.get(Product, 1).quantity == 15
    print("\nTask 1: all checks passed")
