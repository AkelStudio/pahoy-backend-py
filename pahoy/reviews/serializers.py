from rest_framework import serializers
from .models import ContractCrossReview


class ReviewSerializer(serializers.ModelSerializer):
    """
    Serializer for review objects.
    
    Returns all review fields including satisfaction choices.
    """
    
    class Meta:
        model = ContractCrossReview
        fields = (
            "id",
            "contract",
            "client_review",
            "client_satisfaction",
            "talent_review",
            "talent_satisfaction",
        )
        read_only_fields = ("id",)


class ReviewCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating review objects.
    
    Validates and creates new review entries.
    """
    
    class Meta:
        model = ContractCrossReview
        fields = (
            "contract",
            "client_review",
            "client_satisfaction",
            "talent_review",
            "talent_satisfaction",
        )
    
    def validate_client_review(self, value):
        """
        Validate client review.
        
        Args:
            value: Review text to validate
            
        Returns:
            str: Validated review
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value and len(value) > 1200:
            raise serializers.ValidationError(
                "Client review cannot exceed 1200 characters"
            )
        return value
    
    def validate_talent_review(self, value):
        """
        Validate talent review.
        
        Args:
            value: Review text to validate
            
        Returns:
            str: Validated review
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value and len(value) > 1200:
            raise serializers.ValidationError(
                "Talent review cannot exceed 1200 characters"
            )
        return value
    
    def validate_client_satisfaction(self, value):
        """
        Validate client satisfaction score.
        
        Args:
            value: Satisfaction score to validate
            
        Returns:
            int: Validated score
            
        Raises:
            ValidationError: If score is not between 1-5
        """
        if value is not None and value < 1 or value > 5:
            raise serializers.ValidationError(
                "Client satisfaction must be between 1 and 5"
            )
        return value
    
    def validate_talent_satisfaction(self, value):
        """
        Validate talent satisfaction score.
        
        Args:
            value: Satisfaction score to validate
            
        Returns:
            int: Validated score
            
        Raises:
            ValidationError: If score is not between 1-5
        """
        if value is not None and value < 1 or value > 5:
            raise serializers.ValidationError(
                "Talent satisfaction must be between 1 and 5"
            )
        return value


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating review objects.
    
    Validates and updates review entries. All fields are optional.
    """
    
    class Meta:
        model = ContractCrossReview
        fields = (
            "client_review",
            "client_satisfaction",
            "talent_review",
            "talent_satisfaction",
        )
        read_only_fields = ()
    
    def validate_client_review(self, value):
        """
        Validate client review.
        
        Args:
            value: Review text to validate
            
        Returns:
            str: Validated review
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value is not None and len(value) > 1200:
            raise serializers.ValidationError(
                "Client review cannot exceed 1200 characters"
            )
        return value
    
    def validate_talent_review(self, value):
        """
        Validate talent review.
        
        Args:
            value: Review text to validate
            
        Returns:
            str: Validated review
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value is not None and len(value) > 1200:
            raise serializers.ValidationError(
                "Talent review cannot exceed 1200 characters"
            )
        return value
    
    def validate_client_satisfaction(self, value):
        """
        Validate client satisfaction score.
        
        Args:
            value: Satisfaction score to validate
            
        Returns:
            int: Validated score
            
        Raises:
            ValidationError: If score is not between 1-5
        """
        if value is not None and value < 1 or value > 5:
            raise serializers.ValidationError(
                "Client satisfaction must be between 1 and 5"
            )
        return value
    
    def validate_talent_satisfaction(self, value):
        """
        Validate talent satisfaction score.
        
        Args:
            value: Satisfaction score to validate
            
        Returns:
            int: Validated score
            
        Raises:
            ValidationError: If score is not between 1-5
        """
        if value is not None and value < 1 or value > 5:
            raise serializers.ValidationError(
                "Talent satisfaction must be between 1 and 5"
            )
        return value
