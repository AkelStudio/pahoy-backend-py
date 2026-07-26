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


class ReviewListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing review objects.
    
    Returns simplified review fields suitable for list endpoints.
    Includes contract summary for context.
    """
    contract_id = serializers.UUIDField(source="contract.id")
    gig_name = serializers.SerializerMethodField()
    client_name = serializers.SerializerMethodField()
    talent_name = serializers.SerializerMethodField()
    
    class Meta:
        model = ContractCrossReview
        fields = (
            "id",
            "contract_id",
            "gig_name",
            "client_name",
            "talent_name",
            "client_review",
            "client_satisfaction",
            "talent_review",
            "talent_satisfaction",
        )
        read_only_fields = ("id",)

    def get_gig_name(self, obj):
        if obj.contract and obj.contract.gig:
            return obj.contract.gig.name
        return None

    def get_client_name(self, obj):
        if (obj.contract and obj.contract.client
                and obj.contract.client.profile
                and obj.contract.client.profile.user):
            return obj.contract.client.profile.user.username
        return None

    def get_talent_name(self, obj):
        if (obj.contract and obj.contract.gig
                and obj.contract.gig.talent
                and obj.contract.gig.talent.profile
                and obj.contract.gig.talent.profile.user):
            return obj.contract.gig.talent.profile.user.username
        return None


class ReviewCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating review objects.
    
    Validates and creates new review entries. Only accepts client review
    and satisfaction parameters. Talent review fields are left empty.
    """
    
    class Meta:
        model = ContractCrossReview
        fields = (
            "contract",
            "client_review",
            "client_satisfaction",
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
    
    Validates and updates review entries. Accepts unified 'review' and 'satisfaction'
    fields that are channeled to client or talent fields based on user role.
    """
    review = serializers.CharField(required=False, max_length=1200, write_only=True)
    satisfaction = serializers.IntegerField(required=False, min_value=1, max_value=5, write_only=True)
    
    class Meta:
        model = ContractCrossReview
        fields = (
            "review",
            "satisfaction",
            "client_review",
            "client_satisfaction",
            "talent_review",
            "talent_satisfaction"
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
