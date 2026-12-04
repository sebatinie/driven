from django.conf import settings
from django.db import models


class ApiToken(models.Model):
    key = models.CharField(max_length=64, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="api_tokens")
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_id}:{self.key[:4]}..."
