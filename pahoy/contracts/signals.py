from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Contract
from reviews.models import ContractCrossReview


@receiver(post_save, sender=Contract)
def create_review_for_contract(sender, instance, created, **kwargs):
    """Create a review record when a contract is created."""
    if created:
        ContractCrossReview.objects.create(contract=instance)
