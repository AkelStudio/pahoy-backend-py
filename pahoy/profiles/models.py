from django.db import models
from accounts.models import User
import uuid
import os
from django.dispatch import receiver
from django.db.models.signals import post_delete

# Create your models here.


def document_path(instance, filename):
    ext = filename.split('.')[-1]

    return os.path.join(instance.user.id, 'media', f'{uuid.uuid4().hex}.{ext}')


def set_anonymous_user(self):
    '''
    This function is used to create an anonymous user for
    deleted accounts
    '''
    anon = User.objects.create_anonymous_user(
        created_at=self.user.created_at
    )

    return anon


@receiver(post_delete, sender=User)
def clean_sensitive_data(sender, instance, **kwargs):

    '''Remove sensitive data from the user'''
    instance.first_name = ''
    instance.last_name = ''
    instance.bio = ''
    instance.phone_number = ''
    instance.profile_pic = None
    instance.kyc_verified = False
    instance.save()
    '''Remove the user's documents'''


class Profile(models.models):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    user = models.OneToOneField(User, on_delete=models.SET(set_anonymous_user))
    first_name = models.CharField(max_length=70, blank=True)
    last_name = models.CharField(max_length=70, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    location = models.PointField(srid=4326, db_index=True, geography=True)
    profile_pic = models.ImageField(
        upload_to=document_path,  # TODO: Send to S3 and change for a link
        blank=True,
        null=True
        )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    kyc_verified = models.BooleanField(default=False)
    kyc_verified_date = models.DateTimeField()

    def __str__(self):

        return f"{self.user.username} Profile"
