from django.db import models
from talents.models import TalentProfile
import uuid
import os
from pahoy.validators import validate_image_dimensions

# Create your models here.


def document_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join(f'{instance.talent.profile.user.id}/', filename)


class Gig(models.Model):
    
    class Price(models.TextChoices):
        FIXED = 'Fijo', 'Precio fijo por contrato'
        HOURLY = 'Horas', 'Precio por horas de trabajo'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    talent = models.ForeignKey(
        TalentProfile,
        on_delete=models.CASCADE
        )
    name = models.CharField(max_length=255)
    description = models.TextField()
    gig_front_img = models.ImageField(
        upload_to=document_path,
        validators=[validate_image_dimensions],
        blank=True,
        null=True
        )
    gig_secong_img = models.ImageField(
        upload_to=document_path,
        validators=[validate_image_dimensions],
        blank=True,
        null=True
        )
    gig_third_img = models.ImageField(
        upload_to=document_path,
        validators=[validate_image_dimensions],
        blank=True,
        null=True
        )
    price = models.DecimalField(
        decimal_places=2,
        max_digits=10)
    price_type = models.CharField(
        max_length=10,
        choices=Price.choices,
        default=Price.FIXED
        )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    tags = models.JSONField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.talent.profile.user.username} Gig: {self.name}"
