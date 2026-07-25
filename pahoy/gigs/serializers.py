from rest_framework import serializers
from .models import Gig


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
            "images_uris",
            "price",
            "price_type",
            "is_active",
            "tags",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "talent")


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
            "images_uris",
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
            "images_uris",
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
    
    def validate_images_uris(self, value):
        """
        Validate images_uris JSON field.
        
        Args:
            value: List of image URLs
            
        Returns:
            list: Validated list
            
        Raises:
            ValidationError: If not a list
        """
        if not isinstance(value, list):
            raise serializers.ValidationError(
                "Images URIs must be a list of URLs"
            )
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
            "images_uris",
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
    
    def validate_images_uris(self, value):
        """
        Validate images_uris JSON field.
        
        Args:
            value: List of image URLs
            
        Returns:
            list: Validated list
            
        Raises:
            ValidationError: If not a list
        """
        if value is not None and not isinstance(value, list):
            raise serializers.ValidationError(
                "Images URIs must be a list of URLs"
            )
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
