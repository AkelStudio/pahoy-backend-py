from django.db import models
from talents.models import TalentProfile
import uuid
import os

# Create your models here.


def document_path(instance, filename):
    ext = filename.split('.')[-1]

    return os.path.join(instance.user.id, 'gig', f'{uuid.uuid4().hex}.{ext}')


class Gig(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    talent = models.ForeignKey(
        TalentProfile,
        on_delete=models.CASCADE
        )
    name = models.CharField(max_length=255)
    description = models.TextField()
    images_uris = models.JSONField()
    price = models.DecimalField(decimal_places=2, max_digits=10)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    tags = models.JSONField()

    def __str__(self) -> str:
        return f"{self.talent.profile.user.username} Gig: {self.name}"
