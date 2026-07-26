from django.dispatch import receiver
from django.db.models.signals import pre_delete, post_save
from profiles.models import Profile
from .models import User


@receiver(post_save, sender=User)
def create_profile_for_user(sender, instance, created, **kwargs):
    # Create a profile for each user

    if created and not instance.is_anonymous:
        profile = Profile.objects.create(user=instance)
        profile.save()


@receiver(pre_delete, sender=User)
def clean_sensitive_data(sender, instance, **kwargs):

    # Qué hacer con los mensajes al eliminar el usuario anónimo

    if instance.is_anonymous:
        Profile.objects.filter(user=instance).delete()
    else:
        '''Remove sensitive data from the user'''
        from chat.models import Message

        profile = Profile.objects.get(user=instance)
        anonymous_user = User.objects.create_anonymous_user()
        Message.objects.filter(sender_id=instance.id).update(
            sender=anonymous_user,
        )
        profile.user = anonymous_user
        profile.first_name = ''
        profile.last_name = ''
        profile.bio = ''
        profile.phone_number = ''
        profile.profile_pic = None
        profile.kyc_verified = False
        profile.save()
