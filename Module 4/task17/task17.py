import json

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from task17app.models import User


@require_http_methods(["POST"])
def update_balance(request):
    try:
        data = json.loads(request.body)

        # Ensure JSON object
        if not isinstance(data, dict):
            return JsonResponse(
                {'error': 'Invalid JSON payload'},
                status=400
            )

        user_id = data.get('user_id')
        quantity = data.get('quantity')

        # Validate user_id
        if user_id is None:
            return JsonResponse(
                {'error': 'Missing user_id'},
                status=400
            )

        # Validate quantity
        if (
            quantity is None
            or not isinstance(quantity, int)
            or quantity <= 0
        ):
            return JsonResponse(
                {'error': 'Invalid quantity'},
                status=400
            )

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return JsonResponse(
                {'error': 'User not found'},
                status=404
            )

        # Update balance
        user.balance += quantity
        user.save()

        return JsonResponse(
            {
                'balance': user.balance
            },
            status=200
        )

    except json.JSONDecodeError:
        return JsonResponse(
            {'error': 'Invalid JSON'},
            status=400
        )

    except Exception:
        return JsonResponse(
            {'error': 'Server error'},
            status=500
        )

#  json   {
#     "user_id": 1,
#     "quantity": 50
# }