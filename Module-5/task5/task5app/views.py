import json
import logging

from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .exceptions import BadRequestError, NotFoundError
from .services import get_user, update_settings, validate_profile

logger = logging.getLogger(__name__)


@require_POST
def update_user_settings(request, user_id):
    """POST /users/<id>/settings/  body: {"theme": "dark", "language": "fr", ...}

    Pipeline: retrieve user -> validate profile -> update settings, all inside ONE
    transaction so a failure at any stage rolls back every write.

      NotFoundError    -> 404
      BadRequestError  -> 400
      anything else    -> NOT caught: Django's default handler returns a 500
                          (the transaction has already been rolled back by then).
    """
    try:
        payload = json.loads(request.body or b"{}")
        if not isinstance(payload, dict):
            raise ValueError("JSON body must be an object")
    except ValueError:  # json.JSONDecodeError is a ValueError
        return JsonResponse({"status": "error", "message": "Malformed JSON body"}, status=400)

    try:
        with transaction.atomic():
            user = get_user(user_id)
            profile = validate_profile(user)
            user_settings = update_settings(profile, payload)
    except NotFoundError as exc:
        logger.info("404 while updating settings: %s", exc)
        return JsonResponse({"status": "error", "message": str(exc)}, status=404)
    except BadRequestError as exc:
        logger.info("400 while updating settings: %s", exc)
        return JsonResponse({"status": "error", "message": str(exc)}, status=400)

    return JsonResponse(
        {
            "status": "success",
            "settings": {
                "theme": user_settings.theme,
                "language": user_settings.language,
                "notifications_enabled": user_settings.notifications_enabled,
            },
            "update_count": profile.settings_update_count,
        }
    )
