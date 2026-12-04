"""Minimal settings for task15 (development only)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "dev-only-insecure-key-change-me"
DEBUG = True
ALLOWED_HOSTS = ["*"]

# auth + contenttypes are required by DRF (AnonymousUser) and by the ApiToken -> User foreign key.
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "rest_framework",
    "task15app",
]
MIDDLEWARE = []
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        # run_demo.py sets TASK_DB=":memory:" so the demo never touches disk.
        "NAME": os.environ.get("TASK_DB", str(BASE_DIR / "db.sqlite3")),
    }
}

REST_FRAMEWORK = {
    # Authentication classes are set per-view in task15app/views.py
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
TIME_ZONE = "UTC"
