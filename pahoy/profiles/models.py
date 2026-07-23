from django.contrib.gis.db import models
from django.contrib.gis.geos import Point
from accounts.models import User
import uuid
import os
from django.dispatch import receiver
from django.db.models.signals import post_delete, post_save, pre_delete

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


@receiver(post_save, sender=User)
def create_profile_for_user(sender, instance, created, **kwargs):
    # Create a profile for each user

    if created and not instance.is_anonymous:
        Profile.objects.create(user=instance)


@receiver(post_delete, sender=User)
def clean_sensitive_data(sender, instance, **kwargs):

    if instance.is_anonymous:
        try:
            Profile.objects.get(user=instance).delete()
        except Exception as e:
            print(e)
    else:
        '''Remove sensitive data from the user'''
        profile = Profile.objects.get(user=instance)
        profile.user = User.objects.create_anonymous_user()
        profile.first_name = ''
        profile.last_name = ''
        profile.bio = ''
        profile.phone_number = ''
        profile.profile_pic = None
        profile.kyc_verified = False
        profile.save()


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
    first_name = models.CharField(max_length=70, blank=True)
    last_name = models.CharField(max_length=70, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    location = models.PointField(
        srid=4326,
        db_index=True,
        geography=True,
        default=Point(0, 0, srid=4326)
        )
    profile_pic = models.ImageField(
        upload_to=document_path,  # TODO: Send to S3 and change for a link
        blank=True,
        null=True
        )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    kyc_verified = models.BooleanField(default=False)
    kyc_verified_date = models.DateTimeField(blank=True, null=True)

    def __str__(self):

        return f"{self.user.username} Profile"
