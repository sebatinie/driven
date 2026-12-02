from .exceptions import UserNotFoundError
from .models import User


def fetch_user(user_id):
    """ONE query. .get() never returns None, it raises DoesNotExist, so the original
    `if not user:` check was dead code - we translate the exception instead."""
    try:
        return User.objects.get(pk=user_id)
    except User.DoesNotExist as exc:
        raise UserNotFoundError(f"User with id {user_id} not found") from exc
