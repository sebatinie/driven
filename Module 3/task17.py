import logging
from datetime import datetime
from typing import List


# -------------------------
# Logging Configuration
# -------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger("order_management")


# -------------------------
# Custom Exceptions
# -------------------------

class OrderError(Exception):
    """Base exception for all order-related errors."""
    pass


class InvalidOrderError(OrderError):
    """Raised when order data is invalid."""
    pass


class OutOfStockError(OrderError):
    """Raised when inventory is unavailable."""
    pass


class PaymentFailedError(OrderError):
    """Raised when payment processing fails."""
    pass


# -------------------------
# Domain Models
# -------------------------

class Customer:
    def __init__(self, customer_id: str, name: str):
        self.customer_id = customer_id
        self.name = name
        self.orders: List["Order"] = []

    def add_order(self, order: "Order"):
        self.orders.append(order)

    def __repr__(self):
        return f"Customer({self.customer_id}, {self.name})"


class Order:
    def __init__(
        self,
        order_id: str,
        product: str,
        quantity: int,
        price: float
    ):
        self.order_id = order_id
        self.product = product
        self.quantity = quantity
        self.price = price

    @property
    def total_amount(self):
        return self.quantity * self.price

    def __repr__(self):
        return (
            f"Order("
            f"id={self.order_id}, "
            f"product={self.product}, "
            f"qty={self.quantity}, "
            f"price={self.price})"
        )


# -------------------------
# Order Processing Service
# -------------------------

class OrderProcessor:

    def process_order(self, customer: Customer, order: Order):

        logger.info(
            f"Starting order processing | "
            f"Customer={customer.customer_id} | "
            f"Order={order.order_id}"
        )

        try:
            self._validate_order(order)
            self._check_inventory(order)
            self._process_payment(order)

            customer.add_order(order)

            logger.info(
                f"Order processed successfully | "
                f"Customer={customer.customer_id} | "
                f"Order={order.order_id} | "
                f"Amount={order.total_amount}"
            )

            return {
                "status": "SUCCESS",
                "order_id": order.order_id
            }

        except OrderError as e:

            logger.error(
                "Order processing failed",
                extra={
                    "customer_id": customer.customer_id,
                    "order_id": order.order_id,
                    "product": order.product,
                    "error_type": type(e).__name__,
                    "error_message": str(e)
                }
            )

            return {
                "status": "FAILED",
                "order_id": order.order_id,
                "error_type": type(e).__name__,
                "message": str(e)
            }

        except Exception as e:

            logger.exception(
                f"Unexpected system error | "
                f"Customer={customer.customer_id} | "
                f"Order={order.order_id}"
            )

            return {
                "status": "FAILED",
                "order_id": order.order_id,
                "error_type": "SystemError",
                "message": str(e)
            }

    # ---------------------
    # Internal Methods
    # ---------------------

    def _validate_order(self, order: Order):

        if not order.product:
            raise InvalidOrderError(
                "Product name is required."
            )

        if order.quantity <= 0:
            raise InvalidOrderError(
                "Quantity must be greater than zero."
            )

        if order.price <= 0:
            raise InvalidOrderError(
                "Price must be positive."
            )

    def _check_inventory(self, order: Order):

        simulated_stock = {
            "Laptop": 10,
            "Phone": 5,
            "Headphones": 0
        }

        available = simulated_stock.get(order.product, 0)

        if available < order.quantity:
            raise OutOfStockError(
                f"Insufficient stock for {order.product}"
            )

    def _process_payment(self, order: Order):

        # Simulated payment failure rule
        if order.total_amount > 5000:
            raise PaymentFailedError(
                "Payment authorization failed."
            )


# -------------------------
# Example Usage
# -------------------------

processor = OrderProcessor()

customer = Customer(
    customer_id="CUST1001",
    name="Alice"
)

orders = [
    Order("ORD001", "Laptop", 1, 1200),
    Order("ORD002", "Headphones", 1, 150),
    Order("ORD003", "Laptop", 10, 600),
    Order("ORD004", "", 1, 100)
]

for order in orders:
    result = processor.process_order(
        customer,
        order
    )
    print(result)

print("\nCustomer Orders:")
for order in customer.orders:
    print(order)