from .models import User


class UserNotFound(Exception):
    pass


class InvalidProfile(Exception):
    pass


class SettingsUpdateFailed(Exception):
    pass


def get_user_by_id(user_id):
    user = User.objects.filter(id=user_id).first()

    if user is None:
        raise UserNotFound(
            f"User {user_id} not found"
        )

    return user


def validate_profile(user):
    if (
        user.profile is None or
        not user.profile.is_valid()
    ):
        raise InvalidProfile(
            "Profile validation failed"
        )

    return user.profile


def update_settings(
    user,
    profile,
    post_data
):
    if "theme" not in post_data:
        raise SettingsUpdateFailed(
            "theme parameter missing"
        )

    profile.theme = post_data["theme"]
    profile.save()

    user.settings.theme = post_data["theme"]
    user.settings.save()