from rest_framework import serializers
from .models import Contract


class ContractSerializer(serializers.ModelSerializer):
    """
    Serializer for contract objects.

    Returns all contract fields including status, price choices,
    and the client/talent usernames for display.
    """

    client_username = serializers.SerializerMethodField()
    talent_username = serializers.SerializerMethodField()

    class Meta:
        model = Contract
        fields = (
            "id",
            "gig",
            "client",
            "client_username",
            "talent_username",
            "status",
            "price",
            "price_type",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "client")

    def get_client_username(self, obj):
        if obj.client and obj.client.profile and obj.client.profile.user:
            return obj.client.profile.user.username
        return None

    def get_talent_username(self, obj):
        if obj.gig and obj.gig.talent and obj.gig.talent.profile and obj.gig.talent.profile.user:
            return obj.gig.talent.profile.user.username
        return None


class ContractCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating contract objects.

    Validates and creates new contract entries with gig price/price_type
    as defaults.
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

    def create(self, validated_data):
        """
        Create contract with gig's price and price_type if not provided.

        Args:
            validated_data: Dictionary of validated fields

        Returns:
            Contract: Created contract instance
        """
        gig = validated_data.get("gig")
        price = validated_data.get("price")
        price_type = validated_data.get("price_type")

        # Use gig's price and price_type if not provided
        if gig:
            if price is None:
                validated_data["price"] = gig.price
            if price_type is None:
                validated_data["price_type"] = gig.price_type

        return super().create(validated_data)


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
