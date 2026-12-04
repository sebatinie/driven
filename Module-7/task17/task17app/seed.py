from django.contrib.auth import get_user_model

from .models import ApiToken


def seed():
    """Create an active user, an inactive user and a token for each. Idempotent."""
    User = get_user_model()
    active, _ = User.objects.get_or_create(username="alice", defaults={"is_active": True})
    inactive, _ = User.objects.get_or_create(username="mallory", defaults={"is_active": False})
    ApiToken.objects.get_or_create(key="good-token-123", defaults={"user": active})
    ApiToken.objects.get_or_create(key="inactive-token-456", defaults={"user": inactive})
    return {"good": "good-token-123", "inactive": "inactive-token-456"}
