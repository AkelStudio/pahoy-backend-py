from django.db import models
from gigs.models import Gig
from clients.models import ClientProfile
from talents.models import TalentProfile
import uuid

# Create your models here.


class Contract(models.models):

    class Status(models.TextChoices):
        ACTIVE = 'Activo', 'Contrato activo'
        CONCLUDED = 'Concluido', 'Contratación concluida'
        CONFIRMED = 'Confirmado', 'Contrato confirmado'
        DISPUTE = 'Disputa', 'Contrato en disputa'
        CANCELLED = 'Cancelado', 'Contrato cancelado'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    gig = models.ForeignKey(
        Gig,
        on_delete=models.DO_NOTHING,
        null=True
        )
    client = models.ForeignKey(
        ClientProfile,
        on_delete=models.DO_NOTHING,
        null=True
        )
    talent = models.ForeignKey(
        TalentProfile,
        on_delete=models.DO_NOTHING,
        null=True
        )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,  # Optional default value
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
