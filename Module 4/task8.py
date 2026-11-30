import json
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods


@require_http_methods(["POST"])
def update_user_profile(request):
    if request.method != "POST":
        return JsonResponse(
            {"error": "Method not allowed"},
            status=405
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Invalid JSON"},
            status=400
        )

    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return JsonResponse(
            {
                "error": "Both 'name' and 'email' are required"
            },
            status=400
        )

    user = request.user

    user.first_name = name
    user.email = email
    user.save()

    return JsonResponse(
        {
            "success": True,
            "user": {
                "id": user.id,
                "name": user.first_name,
                "email": user.email
            }
        },
        status=200
    )