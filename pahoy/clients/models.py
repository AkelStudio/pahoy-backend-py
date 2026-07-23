from django.db import models
from profiles.models import Profile
import uuid
from django.dispatch import receiver
from django.db.models.signals import post_save

# Create your models here.


@receiver(post_save, sender=Profile)
def create_client_profile(sender, instance, created, **kwargs):
    '''Create a client profile'''

    if created:
        ClientProfile.objects.create(profile=instance)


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
