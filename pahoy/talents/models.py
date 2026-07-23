from django.db import models
from profiles.models import Profile
import uuid
from django.dispatch import receiver
from django.db.models.signals import post_save

# Create your models here.


@receiver(post_save, sender=Profile)
def create_talent_profile(sender, instance, created, **kwargs):
    '''Create a client profile'''

    if created:
        TalentProfile.objects.create(profile=instance)


class TalentProfile(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
        )
    profile = models.OneToOneField(
        Profile, 
        on_delete=models.CASCADE
        )
    # TODO: Payment field or related Payment Model <- Preferred

    def __str__(self):

        return f"{self.profile.user.username} Talent Profile"
