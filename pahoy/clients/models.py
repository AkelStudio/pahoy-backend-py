from django.db import models
from profiles.models import Profile
import uuid


class ClientProfile(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
        )
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)
    # TODO: Billing field or Related Payment Model <- Preferred

    def __str__(self):
        return f"{self.profile.user.username} Client Profile"
