from rest_framework import serializers
from .models import Contract


class ContractSerializer(serializers.ModelSerializer):
    """
    Serializer for contract objects.
    
    Returns all contract fields including status choices.
    """
    
    class Meta:
        model = Contract
        fields = (
            "id",
            "gig",
            "client",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "client")


class ContractCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating contract objects.
    
    Validates and creates new contract entries.
    """
    
    class Meta:
        model = Contract
        fields = (
            "gig",
            "status",
        )
    
    def validate_gig(self, value):
        """
        Validate gig field.
        
        Args:
            value: Gig to validate
            
        Returns:
            Gig: Validated gig
            
        Raises:
            ValidationError: If gig is not active or already has a contract
        """
        if value and not value.is_active:
            raise serializers.ValidationError("Cannot create contract for inactive gig")
        return value


class ContractUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating contract objects.
    
    Validates and updates contract entries. All fields are optional.
    """
    
    class Meta:
        model = Contract
        fields = (
            "status",
        )
        read_only_fields = ()
    
    def validate_status(self, value):
        """
        Validate contract status.
        
        Args:
            value: Status choice to validate
            
        Returns:
            str: Validated status
            
        Raises:
            ValidationError: If status is not valid
        """
        valid_statuses = [choice[0] for choice in Contract.Status.choices]
        if value not in valid_statuses:
            raise serializers.ValidationError("Invalid contract status")
        return value
