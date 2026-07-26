from rest_framework import serializers
from .models import Gig


class GigTalentInfoSerializer(serializers.Serializer):
    """Public talent profile details included in a gig retrieve response."""

    first_name = serializers.CharField(allow_null=True, read_only=True)
    last_name = serializers.CharField(allow_null=True, read_only=True)
    bio = serializers.CharField(allow_null=True, read_only=True)
    profile_pic = serializers.ImageField(allow_null=True, read_only=True)
    location = serializers.SerializerMethodField()

    def get_location(self, profile):
        """Return the user's location in the project's GeoJSON format."""
        if profile.user is None or profile.user.location is None:
            return None

        return {
            "type": "Point",
            "coordinates": [
                profile.user.location.x,
                profile.user.location.y,
            ],
        }


class GigSerializer(serializers.ModelSerializer):
    """
    Serializer for gig objects.
    
    Handles all gig fields including JSON fields for images and tags.
    """
    
    class Meta:
        model = Gig
        fields = (
            "id",
            "talent",
            "name",
            "description",
            "gig_front_img",
            "gig_secong_img",
            "gig_third_img",
            "price",
            "price_type",
            "is_active",
            "tags",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "talent")


class GigRetrieveSerializer(GigSerializer):
    """Detailed gig response including public talent profile information."""

    talent_info = GigTalentInfoSerializer(
        source="talent.profile",
        read_only=True,
    )

    class Meta(GigSerializer.Meta):
        fields = GigSerializer.Meta.fields + ("talent_info",)
        read_only_fields = GigSerializer.Meta.read_only_fields + (
            "talent_info",
        )


class GigListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing gig objects.
    
    Returns simplified gig fields suitable for list endpoints.
    Excludes detailed JSON fields for cleaner responses.
    """
    
    class Meta:
        model = Gig
        fields = (
            "id",
            "talent",
            "name",
            "description",
            "gig_front_img",
            "gig_secong_img",
            "gig_third_img",
            "price",
            "price_type",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class GigCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating gig objects.
    
    Validates and creates new gig entries. The talent is automatically
    set to the current user's talent profile.
    """
    
    class Meta:
        model = Gig
        fields = (
            "name",
            "description",
            "gig_front_img",
            "gig_secong_img",
            "gig_third_img",
            "price",
            "price_type",
            "is_active",
            "tags",
        )
        read_only_fields = ()
    
    def validate_name(self, value):
        """
        Validate gig name.
        
        Args:
            value: Gig name to validate
            
        Returns:
            str: Validated gig name
            
        Raises:
            ValidationError: If value is empty or exceeds max length
        """
        if not value or not value.strip():
            raise serializers.ValidationError("Gig name cannot be empty")
        if len(value) > 255:
            raise serializers.ValidationError(
                "Gig name cannot exceed 255 characters"
            )
        return value.strip()
    
    def validate_description(self, value):
        """
        Validate gig description.
        
        Args:
            value: Description to validate
            
        Returns:
            str: Validated description
            
        Raises:
            ValidationError: If value is empty
        """
        if not value or not value.strip():
            raise serializers.ValidationError("Description cannot be empty")
        return value.strip()
    
    def validate_price(self, value):
        """
        Validate gig price.
        
        Args:
            value: Price to validate
            
        Returns:
            Decimal: Validated price
            
        Raises:
            ValidationError: If price is negative or zero
        """
        if value is None or value <= 0:
            raise serializers.ValidationError(
                "Price must be a positive number"
            )
        return value


class GigUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating gig objects.
    
    Validates and updates gig entries. All fields are optional.
    """
    
    class Meta:
        model = Gig
        fields = (
            "name",
            "description",
            "gig_front_img",
            "gig_secong_img",
            "gig_third_img",
            "price",
            "price_type",
            "is_active",
            "tags",
        )
        read_only_fields = ()
    
    def validate_name(self, value):
        """
        Validate gig name.
        
        Args:
            value: Gig name to validate
            
        Returns:
            str: Validated gig name
            
        Raises:
            ValidationError: If value exceeds max length
        """
        if value is not None and len(value) > 255:
            raise serializers.ValidationError(
                "Gig name cannot exceed 255 characters"
            )
        return value
    
    def validate_description(self, value):
        """
        Validate gig description.
        
        Args:
            value: Description to validate
            
        Returns:
            str: Validated description
            
        Raises:
            ValidationError: If value is empty
        """
        if value is not None and len(value.strip()) == 0:
            raise serializers.ValidationError("Description cannot be empty")
        return value
    
    def validate_price(self, value):
        """
        Validate gig price.
        
        Args:
            value: Price to validate
            
        Returns:
            Decimal: Validated price
            
        Raises:
            ValidationError: If price is negative or zero
        """
        if value is not None and value <= 0:
            raise serializers.ValidationError(
                "Price must be a positive number"
            )
        return value
