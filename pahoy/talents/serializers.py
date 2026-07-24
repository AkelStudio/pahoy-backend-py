from rest_framework import serializers
from .models import TalentProfile


class TalentSerializer(serializers.ModelSerializer):
    """
    Serializer for talent profile objects.

    Returns talent profile data including user information and related skills.
    """

    class Meta:
        model = TalentProfile
        fields = (
            "id",
            "profile",
        )
        read_only_fields = fields
