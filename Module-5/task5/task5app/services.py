from .exceptions import (
    ProfileNotFoundError,
    ProfileValidationError,
    SettingsNotFoundError,
    SettingsUpdateError,
    UserNotFoundError,
)
from .models import Profile, Settings, User

VALID_THEMES = {"light", "dark"}
VALID_LANGUAGES = {"en", "fr", "de", "es"}


def get_user(user_id):
    try:
        return User.objects.get(pk=user_id)
    except User.DoesNotExist as exc:
        raise UserNotFoundError(f"User {user_id} not found") from exc


def validate_profile(user):
    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist as exc:
        raise ProfileNotFoundError(f"Profile for user {user.pk} not found") from exc
    if not profile.full_name.strip():
        raise ProfileValidationError("Profile must have a full name before settings can be changed")
    return profile


def update_settings(profile, data):
    # Write #1 happens BEFORE the payload is validated. If anything below fails,
    # transaction.atomic() in the view must undo this write.
    profile.settings_update_count += 1
    profile.save(update_fields=["settings_update_count"])

    try:
        user_settings = Settings.objects.get(profile=profile)
    except Settings.DoesNotExist as exc:
        raise SettingsNotFoundError(f"Settings for user {profile.user_id} not found") from exc

    theme = data.get("theme", user_settings.theme)
    language = data.get("language", user_settings.language)
    notifications = data.get("notifications_enabled", user_settings.notifications_enabled)

    if theme not in VALID_THEMES:
        raise SettingsUpdateError(f"theme must be one of {sorted(VALID_THEMES)}")
    if language not in VALID_LANGUAGES:
        raise SettingsUpdateError(f"language must be one of {sorted(VALID_LANGUAGES)}")
    if not isinstance(notifications, bool):
        raise SettingsUpdateError("notifications_enabled must be true or false")

    user_settings.theme = theme
    user_settings.language = language
    user_settings.notifications_enabled = notifications
    user_settings.save()
    return user_settings
