from django.dispatch import receiver
from django.db.models.signals import post_delete, post_save
from profiles.models import Profile
from .models import User


@receiver(post_save, sender=User)
def create_profile_for_user(sender, instance, created, **kwargs):
    # Create a profile for each user

    if created and not instance.is_anonymous:
        profile = Profile.objects.create(user=instance)
        profile.save()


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
