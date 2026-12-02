from django.db import models

from .exceptions import UserNotFoundError


class User(models.Model):
    username = models.CharField(max_length=50)
    email = models.EmailField()
    age = models.PositiveIntegerField(default=18)
    referrer_id = models.IntegerField(null=True, blank=True)

    def process_data(self):
        """Business logic that can fail: the referring user must exist."""
        if self.referrer_id is not None and not User.objects.filter(pk=self.referrer_id).exists():
            raise UserNotFoundError(f"Referrer {self.referrer_id} not found")
        return {
            "username": self.username,
            "email_domain": self.email.split("@")[-1],
            "age_group": "minor" if self.age < 18 else "adult",
        }
