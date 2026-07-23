from django.db import models
from contracts.models import Contract
import uuid


# Create your models here.
class ContractCrossReview(models.Model):

    class Satisfaction(models.IntegerChoices):
        MUY_INSATISFECHO = 1, "Muy insatisfecho"
        INSATISFECHO = 2, "Insatisfecho"
        NEUTRAL = 3, "Neutral"
        SATISFECHO = 4, "Satisfecho"
        MUY_SATISFECHO = 5, "Muy satisfecho"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    contract = models.OneToOneField(Contract, on_delete=models.DO_NOTHING)
    client_review = models.TextField(max_length=1200, blank=True)
    client_satisfaction = models.PositiveSmallIntegerField(
        choices=Satisfaction.choices,
        null=True
        )
    talent_review = models.TextField(max_length=1200, blank=True)
    talent_satisfaction = models.PositiveSmallIntegerField(
        choices=Satisfaction.choices,
        null=True
        )
