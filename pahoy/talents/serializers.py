from rest_framework import serializers
from profiles.models import Profile


class TalentSerializer(serializers.ModelSerializer):
    """
    Serializer for talent profile objects.
    
    Returns talent profile data including user and location information.
    """
    
    class Meta:
        model = Profile
        fields = (
            "id",
            "user",
            "first_name",
            "last_name",
            "bio",
            "phone_number",
            "location",
            "profile_pic",
            "kyc_verified",
        )
        read_only_fields = fields
