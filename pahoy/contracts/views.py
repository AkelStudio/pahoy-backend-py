from rest_framework.views import APIView
from rest_framework.response import Response
from pahoy.pagination import PaginatedAPIView
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db import models
from .serializers import (
    ContractSerializer,
    ContractCreateSerializer,
    ContractUpdateSerializer,
)
from .models import Contract
from clients.models import ClientProfile


class ContractListView(PaginatedAPIView):
    """
    API view for listing contract objects filtered by current user.

    Requires authenticated session. Returns contracts where the user is either
    the client or the gig talent.
    Supports filtering by status, price range, created_at, and updated_at.

    Query Parameters:
        - status: Filter by contract status (e.g., Activo, Concluido)
        - min_price: Filter contracts with price >= value
        - max_price: Filter contracts with price <= value
        - min_created_at: Filter contracts created >= date (ISO format: YYYY-MM-DD)
        - max_created_at: Filter contracts created <= date (ISO format: YYYY-MM-DD)
        - min_updated_at: Filter contracts updated >= date (ISO format: YYYY-MM-DD)
        - max_updated_at: Filter contracts updated <= date (ISO format: YYYY-MM-DD)

    Returns 200 OK with contract list on success,
    401 Unauthorized if not authenticated.

    GET /api/contracts/list/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle contract list request with filtering.

        Args:
            request: DRF Request object with optional query parameters for filtering

        Returns:
            Response: 200 OK with filtered contract list on success
            Response: 401 Unauthorized if not authenticated
            Response: 400 Bad Request on invalid filter parameters
        """
        contracts = Contract.objects.all()

        # Filter by current user (as client or gig talent)
        contracts = contracts.filter(
            models.Q(client__profile__user=request.user) |
            models.Q(gig__talent__profile__user=request.user)
        )

        # Filter by status
        stat = request.query_params.get("status")
        if stat:
            contracts = contracts.filter(status=stat)

        # Filter by price range
        min_price = request.query_params.get("min_price")
        max_price = request.query_params.get("max_price")
        if min_price:
            try:
                contracts = contracts.filter(price__gte=float(min_price))
            except ValueError:
                return Response(
                    {"detail": "Invalid min_price value"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        if max_price:
            try:
                contracts = contracts.filter(price__lte=float(max_price))
            except ValueError:
                return Response(
                    {"detail": "Invalid max_price value"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Filter by created_at date range
        min_created_at = request.query_params.get("min_created_at")
        max_created_at = request.query_params.get("max_created_at")
        if min_created_at:
            contracts = contracts.filter(created_at__gte=min_created_at)
        if max_created_at:
            contracts = contracts.filter(created_at__lte=max_created_at)

        # Filter by updated_at date range
        min_updated_at = request.query_params.get("min_updated_at")
        max_updated_at = request.query_params.get("max_updated_at")
        if min_updated_at:
            contracts = contracts.filter(updated_at__gte=min_updated_at)
        if max_updated_at:
            contracts = contracts.filter(updated_at__lte=max_updated_at)

        contracts = contracts.order_by("-created_at", "id")
        page = self.paginate_queryset(contracts)
        serializer = ContractSerializer(page, many=True)

        return self.get_paginated_response(serializer.data)


class ContractRetrieveView(APIView):
    """
    API view for retrieving a single contract object.

    Requires authenticated session and validates contract ownership.
    Returns 200 OK with contract data on success,
    401 Unauthorized if not authenticated, 404 Not Found if contract not found.

    GET /api/contracts/retrieve/{contract_id}/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, contract_id):
        """
        Handle contract retrieval request.

        Args:
            request: DRF Request object
            contract_id: UUID of the contract to retrieve

        Returns:
            Response: 200 OK with contract data on success
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if contract doesn't belong to user
            Response: 404 Not Found if contract doesn't exist
        """
        try:
            contract = self.get_contract_object(contract_id, request.user)
            serializer = ContractSerializer(contract)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Contract.DoesNotExist:
            return Response(
                {"detail": "Contract not found"},
                status=status.HTTP_404_NOT_FOUND
            )

    def get_contract_object(self, contract_id, user):
        """
        Get contract object and verify ownership.

        Args:
            contract_id: UUID of the contract
            user: Request user

        Returns:
            Contract: Contract object if ownership verified

        Raises:
            Contract.DoesNotExist: If contract doesn't exist or belongs to
            another user
        """
        contract = Contract.objects.get(id=contract_id)

        is_client = (
            contract.client is not None
            and contract.client.profile.user == user
        )
        is_talent = (
            contract.gig is not None
            and contract.gig.talent.profile.user == user
        )

        if not is_client and not is_talent:
            raise Contract.DoesNotExist

        return contract


class ContractCreateView(APIView):
    """
    API view for creating contract objects.

    Requires authenticated session. Creates a contract with no client,
    using gig's price and price_type if not provided.

    Request body:
        {
            "gig": "uuid (required, must be active gig)",
            "price": "decimal (optional, uses gig price if not provided)",
            "price_type": "charfield (optional, uses gig price_type if
            not provided)",
            "status": "string (optional, default: Propuesta)"
        }

    POST /api/contracts/create/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Handle contract creation request.

        Args:
            request: DRF Request object with contract data

        Returns:
            Response: 201 Created with contract data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
        """
        serializer = ContractCreateSerializer(
            data=request.data,
            context={"request": request}
        )

        if serializer.is_valid():
            contract = serializer.save(client=None)
            return Response(
                ContractSerializer(contract).data,
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ContractUpdateView(APIView):
    """
    API view for updating contract objects.

    Requires authenticated session and validates contract ownership.
    Returns 200 OK with updated contract data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.

    Request body (all fields optional):
        {
            "status": "string (valid status choice)",
            "price": "decimal (optional)",
            "price_type": "charfield (optional)"
        }

    PATCH /api/contracts/update/{contract_id}/
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, contract_id):
        """
        Handle contract update request.

        Args:
            request: DRF Request object with contract data
            contract_id: UUID of the contract to update

        Returns:
            Response: 200 OK with updated contract data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if contract doesn't belong to user
            Response: 404 Not Found if contract doesn't exist
        """
        try:
            contract = Contract.objects.get(id=contract_id)
        except Contract.DoesNotExist:
            return Response(
                {"detail": "Contract not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ContractUpdateSerializer(
            contract,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(
                ContractSerializer(contract).data,
                status=status.HTTP_200_OK
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ContractDeleteView(APIView):
    """
    API view for deleting contract objects.

    Requires authenticated session and validates contract ownership.
    Returns 204 No Content on success,
    401 Unauthorized if not authenticated.

    DELETE /api/contracts/delete/{contract_id}/
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, contract_id):
        """
        Handle contract deletion request.

        Args:
            request: DRF Request object
            contract_id: UUID of the contract to delete

        Returns:
            Response: 204 No Content on success
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if contract doesn't belong to user
            Response: 404 Not Found if contract doesn't exist
        """
        try:
            contract = self.get_contract_object(contract_id, request.user)
            contract.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Contract.DoesNotExist:
            return Response(
                {"detail": "Contract not found"},
                status=status.HTTP_404_NOT_FOUND
            )

    def get_contract_object(self, contract_id, user):
        """
        Get contract object and verify ownership.

        Args:
            contract_id: UUID of the contract
            user: Request user

        Returns:
            Contract: Contract object if ownership verified

        Raises:
            Contract.DoesNotExist: If contract doesn't exist or belongs
            to another user
        """
        contract = Contract.objects.get(id=contract_id)

        is_client = (
            contract.client is not None
            and contract.client.profile.user == user
        )
        is_talent = (
            contract.gig is not None
            and contract.gig.talent.profile.user == user
        )

        if not is_client and not is_talent:
            raise Contract.DoesNotExist

        return contract


class ContractAcceptView(APIView):
    """
    API view for accepting a contract proposal.

    Requires authenticated session. Updates the contract by:
    - Setting the current user's ClientProfile as the client
    - Updating status to ACTIVE
    - Validating that the contract status was previously PROPOSAL

    PATCH /api/contracts/accept/{contract_id}/
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, contract_id):
        """
        Handle contract acceptance request.

        Args:
            request: DRF Request object
            contract_id: UUID of the contract to accept

        Returns:
            Response: 200 OK with updated contract data on success
            Response: 400 Bad Request if validation fails
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if contract doesn't exist
        """
        try:
            contract = Contract.objects.get(id=contract_id)
        except Contract.DoesNotExist:
            return Response(
                {"detail": "Contract not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if contract.status != Contract.Status.PROPOSAL:
            return Response(
                {
                    "detail": (
                        "Can only accept contracts with status PROPOSAL. "
                        f"Current status: {contract.status}"
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            client_profile = ClientProfile.objects.get(
                profile__user=request.user
            )
        except ClientProfile.DoesNotExist:
            return Response(
                {"detail": "Client profile not found for current user"},
                status=status.HTTP_404_NOT_FOUND
            )

        contract.client = client_profile
        contract.status = Contract.Status.ACTIVE
        contract.save()

        serializer = ContractSerializer(contract)
        return Response(serializer.data, status=status.HTTP_200_OK)
