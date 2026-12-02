from django.db import models


class User(models.Model):
    username = models.CharField(
        max_length=100,
        unique=True
    )

    email = models.EmailField(
        unique=True
    )

    def __str__(self):
        return self.username

class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    theme = models.CharField(
        max_length=50,
        default="light"
    )

    age = models.IntegerField(
        null=True,
        blank=True
    )

    def is_valid(self):
        """
        Sample validation logic.
        """
        return self.age is not None and self.age >= 18

    def __str__(self):
        return f"{self.user.username} Profile"


class UserSettings(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="settings"
    )

    theme = models.CharField(
        max_length=50,
        default="light"
    )

    notifications_enabled = models.BooleanField(
        default=True
    )

    def __str__(self):
        return f"{self.user.username} Settings"