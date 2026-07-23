from rest_framework import serializers
from profiles.models import Profile
from skills.models import Skill


class SkillListSerializer(serializers.ModelSerializer):
    """
    Serializer for skill objects in talent profile.
    
    Returns skill data without talent relationship info (redundant in talent context).
    """
    
    class Meta:
        model = Skill
        fields = (
            "id",
            "name",
            "description",
            "proficiency",
            "years",
        )
        read_only_fields = fields


class TalentSerializer(serializers.ModelSerializer):
    """
    Serializer for talent profile objects.
    
    Returns talent profile data including user information and related skills.
    """
    skills = SkillListSerializer(many=True, read_only=True)
    
    class Meta:
        model = Profile
        fields = (
            "id",
            "user",
            "first_name",
            "last_name",
            "bio",
            "phone_number",
            "profile_pic",
            "kyc_verified",
            "skills",
        )
        read_only_fields = fields
