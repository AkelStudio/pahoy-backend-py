from django.db import models
from profile.models import Profile
import uuid

# Create your models here.


class ClientProfile(models.models):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
        )
    profile = models.OneToOneField(Profile, on_delete=models.DO_NOTHING)
    # TODO: Billing field or Related Payment Model <- Preferred

    def __str__(self):
        return f"{self.profile.user.username} Client Profile"
