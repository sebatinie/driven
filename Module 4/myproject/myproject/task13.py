from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Item


@require_POST
def create_or_modify_item(request):
    # Get item name from POST data
    name = request.POST.get("name")

    if not name:
        return JsonResponse({
            "success": False,
            "message": "Item name is required."
        }, status=400)

    # Get user role from middleware-populated META
    user_role = request.META.get("HTTP_USER_ROLE", "").lower()

    # Check if item already exists
    existing_item = Item.objects.filter(name=name).first()

    if existing_item:
        # Item exists
        if user_role == "admin":
            # Allow modification
            existing_item.modified_by = user_role
            existing_item.save()

            return JsonResponse({
                "success": True,
                "message": f"Existing item '{name}' modified successfully by admin."
            })
        else:
            return JsonResponse({
                "success": False,
                "message": "Item already exists. Only admins can modify existing items."
            }, status=403)

    # Item does not exist, create new item
    Item.objects.create(
        name=name,
        modified_by=user_role
    )

    return JsonResponse({
        "success": True,
        "message": f"Item '{name}' created successfully."
    }, status=201)
