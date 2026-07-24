from django.db import models
from gigs.models import Gig
from clients.models import ClientProfile
import uuid

# Create your models here.


class Contract(models.Model):

    class Status(models.TextChoices):
        ACTIVE = 'Activo', 'Contrato activo'
        CONCLUDED = 'Concluido', 'Contratación concluida'
        CONFIRMED = 'Confirmado', 'Contrato confirmado'
        DISPUTE = 'Disputa', 'Contrato en disputa'
        CANCELLED = 'Cancelado', 'Contrato cancelado'
        PROPOSAL = 'Propuesta', 'Propuesta de contrato'

    class Price(models.TextChoices):
        FIXED = 'Fijo', 'Precio fijo por contrato'
        HOURLY = 'Horas', 'Precio por horas de trabajo'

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
        on_delete=models.CASCADE,
        null=True
        )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PROPOSAL,
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True
        )
    price_type = models.CharField(
        max_length=10,
        choices=Price.choices,
        default=Price.FIXED
        )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
