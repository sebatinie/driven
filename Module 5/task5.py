from django.shortcuts import render
from django.http import HttpResponseBadRequest, HttpResponseNotFound
from django.db import transaction
import logging

logger = logging.getLogger(__name__)
from .services import (
    get_user_by_id,
    validate_profile,
    update_settings,
    UserNotFound,
    InvalidProfile,
    SettingsUpdateFailed,
)


class UserNotFound(Exception):
    pass


class InvalidProfile(Exception):
    pass


class SettingsUpdateFailed(Exception):
    pass


def update_user_settings(request, user_id):
    if request.method != "POST":
        return HttpResponseBadRequest(
            "Only POST requests are allowed"
        )
    try:
        user = get_user_by_id(user_id)
        profile = validate_profile(user)

        with transaction.atomic():
            update_settings(user, profile, request.POST)

        return render(
            request,
            "success.html",
            {"user": user}
        )

    except UserNotFound:
        return HttpResponseNotFound("User not found")

    except InvalidProfile:
        return HttpResponseBadRequest("Profile is invalid")

    except SettingsUpdateFailed as e:
        logger.exception("An unexpected error occurred")
        return HttpResponseBadRequest(
            "Settings update failed"
        )

    except Exception as e:
        logger.exception("An unexpected error occurred")
        raise

