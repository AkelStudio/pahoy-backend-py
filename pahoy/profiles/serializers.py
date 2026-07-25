from rest_framework import serializers
from .models import Profile


class ProfileViewSerializer(serializers.ModelSerializer):
    """
    Serializer for retrieving profile information.
    
    Returns all profile fields for read-only access.
    """
    
    class Meta:
        model = Profile
        fields = (
            "id",
            "user",
            "first_name",
            "last_name",
            "birth_date",
            "bio",
            "phone_number",
            "document_id",
            "profile_pic",
            "created_at",
            "updated_at",
            "kyc_verified",
            "kyc_verified_date",
            "onboarding_complete",
        )
        read_only_fields = fields


class ProfileUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating profile information.
    
    Validates and updates profile fields excluding sensitive data.
    Handles user relationship validation and geospatial data.
    """
    
    class Meta:
        model = Profile
        fields = (
            "first_name",
            "last_name",
            "birth_date",
            "bio",
            "phone_number",
            "document_id",
            "profile_pic",
            "onboarding_complete",
        )
        read_only_fields = ()

    _ONBOARDING_REQUIRED_FIELDS = (
        "first_name",
        "last_name",
        "birth_date",
        "document_id",
    )

    @staticmethod
    def _is_filled(value):
        if value is None:
            return False
        if isinstance(value, str):
            return bool(value.strip())
        return True

    def validate(self, attrs):
        """Require identity fields when onboarding is complete or completing."""
        current_profile = self.instance
        was_complete = bool(
            getattr(current_profile, "onboarding_complete", False)
        )
        will_be_complete = attrs.get("onboarding_complete", was_complete)

        if was_complete or will_be_complete:
            missing_fields = []
            for field in self._ONBOARDING_REQUIRED_FIELDS:
                value = attrs.get(
                    field,
                    getattr(current_profile, field, None),
                )
                if not self._is_filled(value):
                    missing_fields.append(field)

            if missing_fields:
                raise serializers.ValidationError({
                    field: "This field is required to complete onboarding."
                    for field in missing_fields
                })

        return attrs

    def validate_first_name(self, value):
        """
        Validate first_name field.
        
        Args:
            value: First name to validate
            
        Returns:
            str: Validated first name
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value and len(value) > 70:
            raise serializers.ValidationError("First name cannot exceed 70 characters")
        return value
    
    def validate_last_name(self, value):
        """
        Validate last_name field.
        
        Args:
            value: Last name to validate
            
        Returns:
            str: Validated last name
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value and len(value) > 70:
            raise serializers.ValidationError("Last name cannot exceed 70 characters")
        return value
    
    def validate_bio(self, value):
        """
        Validate bio field.
        
        Args:
            value: Bio text to validate
            
        Returns:
            str: Validated bio
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value and len(value) > 500:
            raise serializers.ValidationError("Bio cannot exceed 500 characters")
        return value
    
    def validate_phone_number(self, value):
        """
        Validate phone_number field.
        
        Args:
            value: Phone number to validate
            
        Returns:
            str: Validated phone number
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value and len(value) > 15:
            raise serializers.ValidationError("Phone number cannot exceed 15 characters")
        return value
    
    def validate_birth_date(self, value):
        """
        Validate birth_date field.
        
        Args:
            value: Birth date to validate
            
        Returns:
            date: Validated birth date
            
        Raises:
            ValidationError: If date is in the future
        """
        from datetime import date
        if value and value > date.today():
            raise serializers.ValidationError("Birth date cannot be in the future")
        return value
