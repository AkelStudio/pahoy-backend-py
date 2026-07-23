from rest_framework import serializers
from .models import Skill


class SkillViewSerializer(serializers.ModelSerializer):
    """
    Serializer for retrieving skill objects.
    
    Returns complete skill data including talent profile information.
    """
    talent_name = serializers.CharField(source="talent.profile.username")
    talent_email = serializers.CharField(source="talent.profile.user.email")
    
    class Meta:
        model = Skill
        fields = (
            "id",
            "talent",
            "talent_name",
            "talent_email",
            "name",
            "description",
            "proficiency",
            "years",
        )
        read_only_fields = fields


class SkillUserListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing current user's skills.
    
    Returns simplified skill data without talent relationship (redundant in user context).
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


class SkillSearchSerializer(serializers.ModelSerializer):
    """
    Serializer for searching skill objects by location and keywords.
    
    Returns skill data with talent relationship info.
    """
    
    class Meta:
        model = Skill
        fields = (
            "id",
            "talent",
            "name",
            "description",
            "proficiency",
            "years",
        )
        read_only_fields = fields


class SkillListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing skill objects filtered by TalentProfile.
    
    Returns skill data with talent relationship info.
    """
    
    class Meta:
        model = Skill
        fields = (
            "id",
            "talent",
            "name",
            "description",
            "proficiency",
            "years",
        )
        read_only_fields = fields


class SkillUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating skill objects.
    
    Validates and updates skill entries.
    """
    
    class Meta:
        model = Skill
        fields = (
            "name",
            "description",
            "proficiency",
            "years",
        )
        read_only_fields = ()
    
    def validate_name(self, value):
        """
        Validate skill name.
        
        Args:
            value: Skill name to validate
            
        Returns:
            str: Validated skill name
            
        Raises:
            ValidationError: If value is empty or exceeds max length
        """
        if not value or not value.strip():
            raise serializers.ValidationError("Skill name cannot be empty")
        if len(value) > 200:
            raise serializers.ValidationError(
                "Skill name cannot exceed 200 characters"
            )
        return value.strip()
    
    def validate_description(self, value):
        """
        Validate skill description.
        
        Args:
            value: Description to validate
            
        Returns:
            str: Validated description
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if len(value) > 1200:
            raise serializers.ValidationError(
                "Description cannot exceed 1200 characters"
            )
        return value
    
    def validate_proficiency(self, value):
        """
        Validate proficiency level.
        
        Args:
            value: Proficiency choice value
            
        Returns:
            str: Validated proficiency
            
        Raises:
            ValidationError: If value is not a valid choice
        """
        valid_choices = [str(choice[0]) for choice in Skill.Proficiency.choices]
        if value not in valid_choices:
            raise serializers.ValidationError(
                "Invalid proficiency level"
            )
        return value
    
    def validate_years(self, value):
        """
        Validate years of experience.
        
        Args:
            value: Years choice value
            
        Returns:
            str: Validated years
            
        Raises:
            ValidationError: If value is not a valid choice
        """
        valid_choices = [str(choice[0]) for choice in Skill.Years.choices]
        if value not in valid_choices:
            raise serializers.ValidationError(
                "Invalid years of experience selection"
            )
        return value


class SkillCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating skill objects.
    
    Validates and creates new skill entries. The talent is automatically
    set to the current user's talent profile.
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
        read_only_fields = ("id",)
    
    def validate_name(self, value):
        """
        Validate skill name.
        
        Args:
            value: Skill name to validate
            
        Returns:
            str: Validated skill name
            
        Raises:
            ValidationError: If value is empty or exceeds max length
        """
        if not value or not value.strip():
            raise serializers.ValidationError("Skill name cannot be empty")
        if len(value) > 200:
            raise serializers.ValidationError(
                "Skill name cannot exceed 200 characters"
            )
        return value.strip()
    
    def validate_description(self, value):
        """
        Validate skill description.
        
        Args:
            value: Description to validate
            
        Returns:
            str: Validated description
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if len(value) > 1200:
            raise serializers.ValidationError(
                "Description cannot exceed 1200 characters"
            )
        return value
    
    def validate_proficiency(self, value):
        """
        Validate proficiency level.
        
        Args:
            value: Proficiency choice value
            
        Returns:
            str: Validated proficiency
            
        Raises:
            ValidationError: If value is not a valid choice
        """
        valid_choices = [choice[0] for choice in Skill.Proficiency.choices]
        if value not in valid_choices:
            raise serializers.ValidationError(
                "Invalid proficiency level"
            )
        return value
    
    def validate_years(self, value):
        """
        Validate years of experience.
        
        Args:
            value: Years choice value
            
        Returns:
            str: Validated years
            
        Raises:
            ValidationError: If value is not a valid choice
        """
        valid_choices = [choice[0] for choice in Skill.Years.choices]
        if value not in valid_choices:
            raise serializers.ValidationError(
                "Invalid years of experience selection"
            )
        return value
