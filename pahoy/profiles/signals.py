from .models import Profile
from clients.models import ClientProfile
from talents.models import TalentProfile
from django.dispatch import receiver
from django.db.models.signals import post_save


# Create your models here.


@receiver(post_save, sender=Profile)
def create_client_for_profile(sender, instance, created, **kwargs):
    '''Create a client profile'''

    if created:
        client = ClientProfile.objects.create(profile=instance)
        client.save()


@receiver(post_save, sender=Profile)
def create_talent_for_profile(sender, instance, created, **kwargs):
    '''Create a client profile'''

    if created:
        talent = TalentProfile.objects.create(profile=instance)
        talent.save()
