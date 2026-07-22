from django.db import models
from profile.models import Profile
import os
import uuid

# Create your models here.


def document_path(instance, filename):
    ext = filename.split('.')[-1]

    return os.path.join(instance.profile.user.id, 'kyc', f'{uuid.uuid4().hex}.{ext}')


class Kyc(models.models):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)
    # KYC data
    kyc_pic = models.ImageField(upload_to=document_path, blank=True)
    kyc_document = models.ImageField(upload_to=document_path, blank=True)
    kyc_document_number = models.CharField(max_length=25, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.user.username} KYC request. Created at {self.created_at}"
