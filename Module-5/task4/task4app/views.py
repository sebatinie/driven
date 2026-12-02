from django.core.exceptions import ObjectDoesNotExist
from django.http import JsonResponse

from .models import Profile, Settings, User


def user_overview(request, user_id):
    """Fetch user -> profile -> settings, with a distinct 404 for each missing step.

    Deliberately uses Model.objects.get() inside try/except ObjectDoesNotExist
    (no get_object_or_404 shortcut, as the question requires).
    """
    try:
        user = User.objects.get(pk=user_id)
    except ObjectDoesNotExist:
        return JsonResponse({"status": "error", "message": f"User {user_id} not found"}, status=404)

    try:
        profile = Profile.objects.get(user=user)
    except ObjectDoesNotExist:
        return JsonResponse(
            {"status": "error", "message": f"Profile for user {user_id} not found"}, status=404
        )

    try:
        user_settings = Settings.objects.get(profile=profile)
    except ObjectDoesNotExist:
        return JsonResponse(
            {"status": "error", "message": f"Settings for user {user_id} not found"}, status=404
        )

    return JsonResponse(
        {
            "status": "success",
            "user": {"id": user.pk, "username": user.username, "email": user.email},
            "profile": {"id": profile.pk, "full_name": profile.full_name, "bio": profile.bio},
            "settings": {
                "id": user_settings.pk,
                "theme": user_settings.theme,
                "language": user_settings.language,
                "notifications_enabled": user_settings.notifications_enabled,
            },
        }
    )
