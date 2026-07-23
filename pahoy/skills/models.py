from django.db import models
import uuid
from talents.models import TalentProfile

# Create your models here.


class Skill(models.Model):

    class Proficiency(models.IntegerChoices):
        BEGINNER = 1, 'Aprendiz'
        INTERMEDIATE = 2, 'Principiante'
        ADVANCED = 3, 'Avanzado'
        EXPERT = 4, 'Experto'
        ARTISAN = 5, 'Artesano'
    
    class Years(models.IntegerChoices):
        GROUP_A = 0, 'Hasta 1 año'
        GROUP_B = 1, 'De 1 a 3 años'
        GROUP_C = 3, 'De 3 a 5 años'
        GROUP_D = 5, 'de 5 a 7 años'
        GROUP_E = 7, 'Más de 7 años'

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
    years = models.CharField(
        choices=Years.choices,
        default=Years.GROUP_A
        )

    def __str__(self):
        return self.name
