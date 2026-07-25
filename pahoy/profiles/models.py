from django.contrib.gis.db import models
from accounts.models import User
import uuid
import os
from pahoy.validators import validate_image_dimensions

# Create your models here.


def document_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join(f'{instance.user.id}/', filename)


def set_anonymous_user():
    '''
    This function is used to create an anonymous user for
    deleted accounts
    '''
    anon = User.objects.create_anonymous_user()
    print("Anonymous user set")

    return anon


class Profile(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    user = models.OneToOneField(
        User,
        on_delete=models.DO_NOTHING,
        null=True
        )
    first_name = models.CharField(max_length=70, blank=True, null=True)
    last_name = models.CharField(max_length=70, blank=True, null=True)
    birth_date = models.DateField(null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    document_id = models.CharField(max_length=25, blank=True, null=True)
    profile_pic = models.ImageField(
        upload_to=document_path,
        validators=[validate_image_dimensions],
        blank=True,
        null=True
        )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    kyc_verified = models.BooleanField(default=False)
    kyc_verified_date = models.DateTimeField(blank=True, null=True)
    onboarding_complete = models.BooleanField(default=False)

    def __str__(self):

        return f"{self.user.username} Profile"
