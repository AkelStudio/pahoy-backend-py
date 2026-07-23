from rest_framework import serializers
from .models import Contract


class ContractSerializer(serializers.ModelSerializer):
    """
    Serializer for contract objects.

    Returns all contract fields including status and price choices.
    """

    class Meta:
        model = Contract
        fields = (
            "id",
            "gig",
            "client",
            "status",
            "price",
            "price_type",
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
            "price",
            "price_type",
        )
        read_only_fields = ("status",)

    def validate_gig(self, value):
        """
        Validate gig field.

        Args:
            value: Gig to validate

        Returns:
            Gig: Validated gig

        Raises:
            ValidationError: If gig is not active
        """
        if value and not value.is_active:
            raise serializers.ValidationError(
                "Cannot create contract for inactive gig"
            )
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
            "price",
            "price_type",
        )
        read_only_fields = ()

    def validate(self, attrs):
        """
        Validate update request.

        Prevents updates on concluded or cancelled contracts.

        Args:
            attrs: Dictionary of validated data

        Returns:
            dict: Validated attributes

        Raises:
            ValidationError: If contract is concluded or cancelled
        """
        contract = self.instance

        if contract:
            closed_statuses = [
                Contract.Status.CONCLUDED,
                Contract.Status.CANCELLED,
            ]

            if contract.status in closed_statuses:
                raise serializers.ValidationError(
                    "Cannot update a concluded or cancelled contract"
                )

        return attrs
