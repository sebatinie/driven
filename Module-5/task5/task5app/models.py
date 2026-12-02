from django.db import models


class User(models.Model):
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField()


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=100, blank=True)
    # Bookkeeping counter written at the START of the update; used to prove rollback works.
    settings_update_count = models.PositiveIntegerField(default=0)


class Settings(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE, related_name="settings")
    theme = models.CharField(max_length=10, default="light")
    language = models.CharField(max_length=5, default="en")
    notifications_enabled = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "settings"
