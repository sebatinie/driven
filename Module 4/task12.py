from django.http import JsonResponse

# Product prices
PRICES = {
    "1": 100,
    "2": 50,
    "3": 200
}


def calculate_total(request):
    try:
        # Extract query parameters
        product_id = request.GET.get("product_id")
        quantity = request.GET.get("quantity")
        discount_code = request.GET.get("discount_code")

        # Validate required parameters
        if product_id is None or quantity is None:
            return JsonResponse({
                "status": "error",
                "message": "product_id and quantity are required"
            }, status=400)

        # Convert to integers
        product_id_int = int(product_id)
        quantity_int = int(quantity)

        # Validate positive integers
        if product_id_int <= 0 or quantity_int <= 0:
            return JsonResponse({
                "status": "error",
                "message": "product_id and quantity must be positive integers"
            }, status=400)

        # Validate product exists
        if product_id not in PRICES:
            return JsonResponse({
                "status": "error",
                "message": "Invalid product_id"
            }, status=400)

        # Calculate total
        price = PRICES[product_id]
        total = price * quantity_int

        # Apply discount if discount code provided
        discount_applied = False

        if discount_code:
            total *= 0.9  # 10% discount
            discount_applied = True

        return JsonResponse({
            "status": "success",
            "total": round(total, 2),
            "discount_applied": discount_applied
        })

    except ValueError:
        return JsonResponse({
            "status": "error",
            "message": "product_id and quantity must be integers"
        }, status=400)