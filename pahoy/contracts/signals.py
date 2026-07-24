from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Contract
from chat.models import ChatRoom
from reviews.models import ContractCrossReview


@receiver(post_save, sender=Contract)
def create_review_for_contract(sender, instance, created, **kwargs):
    # Create a profile for each user

    if created:
        ContractCrossReview.objects.create(contract=instance)

'''
@receiver(post_save, sender=Contract)
def create_chat_room_for_contract(sender, instance, created, **kwargs):
    """Create a chat room when a contract is created."""
    if created:
        
        # Create the chat room
        room = ChatRoom.objects.create(contract=instance)
        
        # Add participants: client and talent
        room.participants.add(instance.client.profile.user)
        room.participants.add(instance.gig.talent.profile.user)
        
        # Save to set the name based on contract
        room.save()
'''