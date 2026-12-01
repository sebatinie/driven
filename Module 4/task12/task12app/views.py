from django.http import JsonResponse

PRICES = {
    "1": 100,
    "2": 50,
    "3": 200
}


def calculate_total(request):
    product_id = request.GET.get("product_id")
    quantity = request.GET.get("quantity")
    discount_code = request.GET.get("discount_code")

    try:
        if not product_id or not quantity:
            return JsonResponse({
                "status": "error",
                "message": "product_id and quantity are required"
            }, status=400)

        product_id_int = int(product_id)
        quantity_int = int(quantity)

        if product_id_int <= 0 or quantity_int <= 0:
            return JsonResponse({
                "status": "error",
                "message": "product_id and quantity must be positive integers"
            }, status=400)

        if product_id not in PRICES:
            return JsonResponse({
                "status": "error",
                "message": "Invalid product_id"
            }, status=400)

        total = PRICES[product_id] * quantity_int

        discount_applied = False

        if discount_code:
            total *= 0.9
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