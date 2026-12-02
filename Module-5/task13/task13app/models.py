from django.db import models


class User(models.Model):
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField()

    def to_dict(self):
        # The original code called user.to_dict() but Django models don't have one.
        return {"id": self.pk, "username": self.username, "email": self.email}
