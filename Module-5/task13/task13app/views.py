"""
Original code - bugs found and fixed:

  1. `loggng.getLogger` typo -> NameError at import time (logging.getLogger).
  2. `User` was never imported.
  3. UserNotFoundError was never raised: get_user_view called User.objects.get() directly,
     which raises User.DoesNotExist, so the 404 branch was unreachable and a missing user
     returned a 500 "Server error".
  4. fetch_user() existed but the view never used it; and its `if not user` check can never
     be true (.get() raises instead of returning None).
  5. A view must accept `request` as its first argument.
  6. user.to_dict() did not exist on the model.
  7. `except Exception` called every failure a "Database error"; now only genuine database
     errors (django.db.Error) are logged as such and mapped to 500.
"""
import logging

from django.db import Error as DatabaseErrorBase
from django.http import JsonResponse

from .exceptions import UserNotFoundError
from .services import fetch_user

logger = logging.getLogger(__name__)


def get_user_view(request, user_id):
    try:
        user = fetch_user(user_id)
        return JsonResponse({"user": user.to_dict()})
    except UserNotFoundError:
        logger.error("User %s not found", user_id)
        return JsonResponse({"error": "User not found"}, status=404)
    except DatabaseErrorBase as exc:  # OperationalError, InterfaceError, ...
        logger.error("Database error: %s", exc)
        return JsonResponse({"error": "Server error"}, status=500)
