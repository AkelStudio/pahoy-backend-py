from django.db import models
import uuid
from talents.models import TalentProfile

# Create your models here.


class Skill(models.models):

    class Proficiency(models.IntegerChoices):
        BEGINNER = 1, 'Aprendiz'
        INTERMEDIATE = 2, 'Principiante'
        ADVANCED = 3, 'Avanzado'
        EXPERT = 4, 'Experto'
        ARTISAN = 5, 'Artesano'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False)
    talent = models.ForeignKey(
        TalentProfile,
        related_name='skills',
        blank=True,
        on_delete=models.CASCADE
        )
    name = models.CharField(max_length=200)
    description = models.TextField(max_length=1200)
    proficiency = models.CharField(
        choices=Proficiency.choices,
        default=Proficiency.INTERMEDIATE
        )
    years = models.PositiveIntegerField(max=100)

    def __str__(self):
        return self.name
