"""
Original code - bugs found and fixed:

  1. `except Exception` around User.objects.get() mapped EVERY error (even a dead database)
     to "User not found" / 404. Only User.DoesNotExist means "not found".
  2. ValidationError returned status 500; malformed input is a client error -> 400.
  3. Three separate try blocks (and an unused get_object_or_404 import) -> one try with
     handlers ordered most-specific first, which is also easier to read.
  4. full_clean() runs validate_unique(), which issues an extra query; we only need field
     validation here, so validate_unique=False avoids the redundant query.
  5. Error body for 400 now says WHAT was invalid (e.message_dict) instead of "Invalid data".
  6. Unexpected errors are now logged before returning 500 (they were silently swallowed).
"""
import logging

from django.core.exceptions import ValidationError
from django.http import JsonResponse

from .exceptions import UserNotFoundError
from .models import User

logger = logging.getLogger(__name__)


def process_user_view(request, user_id):
    try:
        user = User.objects.get(pk=user_id)
        user.full_clean(validate_unique=False)
        result = user.process_data()
    except User.DoesNotExist:
        return JsonResponse({"error": "User not found"}, status=404)
    except ValidationError as exc:
        return JsonResponse({"error": "Invalid data", "details": exc.message_dict}, status=400)
    except UserNotFoundError as exc:
        return JsonResponse({"error": "Processing failed", "details": str(exc)}, status=404)
    except Exception:
        logger.exception("Unexpected error processing user %s", user_id)
        return JsonResponse({"error": "Server error"}, status=500)

    return JsonResponse({"success": True, "data": result}, status=200)
