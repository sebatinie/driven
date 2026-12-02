import json

from channels.layers import get_channel_layer
from django.http import JsonResponse
from django.shortcuts import render

from .consumers import publish_order_update


def index(request):
    return render(request, "task6app/orders.html")


async def publish(request):
    """POST {"orderId": 7, "status": "shipped"} -> broadcast to everyone watching order 7."""
    if request.method != "POST":  # manual check: @require_POST is unreliable on async views before Django 5.0
        return JsonResponse({"error": "POST required"}, status=405)

    try:
        payload = json.loads(request.body or b"{}")
        if not isinstance(payload, dict):
            raise ValueError
    except ValueError:
        return JsonResponse({"published": False, "error": "Malformed JSON body"}, status=400)

    sent = await publish_order_update(get_channel_layer(), payload)
    return JsonResponse({"published": sent})
