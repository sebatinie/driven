class ValidationError(Exception):
    def __init__(self, message, error_code=None):
        self.message=message
        self.error_code = error_code
        super().__init__(message)

class InvalidProductException(ValidationError):
    pass

class OutOfStockException(ValidationError):
    pass

def validate_product(product_data):
    try:
        if not product_data.get('name'):
            raise InvalidProductException("Product name is missing", error_code="P001")
        if product_data.get('stock') == 0:
            raise OutOfStockException("Product out of stock", error_code="P002")
        price=product_data.get("price")
        if price is None or price < 0:
            raise ValidationError("Invalid price", error_code="P003")
        return {"status": "valid", "data": product_data}
    except OutOfStockException as e:
        print(f"Stock error {e.error_code}: {e}")
        raise
    except ValidationError as e:
        print(f"Validation error {e.error_code}: {e}")
        return {"status": "error", "message": str(e), "code": e.error_code}
try:
    validate_product({"name": "Laptop", "stock": 0, "price": 999})
except OutOfStockException as e:
    print("Caught by caller:", e)
print(validate_product({"name": "", "stock": 10, "price": 500}))
print(validate_product({"name": "Phone", "stock": 5, "price": -100}))