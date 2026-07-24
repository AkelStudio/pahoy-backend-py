from django.db import models
from profiles.models import Profile
import uuid


class TalentProfile(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    profile = models.OneToOneField(
        Profile,
        on_delete=models.CASCADE,
    )

    def __str__(self):
        return f"{self.profile.user.username} Talent Profile"
