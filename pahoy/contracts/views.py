from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from gigs.models import Gig
from .serializers import (
    ContractSerializer,
    ContractCreateSerializer,
    ContractUpdateSerializer,
)
from .models import Contract


class ContractListView(APIView):
    """
    API view for listing contract objects filtered by ClientProfile.
    
    Requires authenticated session. Returns contracts for a specific client.
    Returns 200 OK with contract list on success,
    401 Unauthorized if not authenticated, 404 Not Found if client not found.
    
    GET /api/contracts/list/?client=<client_uuid>
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle contract list request.
        
        Args:
            request: DRF Request object with client UUID in query params
            
        Returns:
            Response: 200 OK with contract list on success
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if client not found
            Response: 403 Forbidden if client doesn't belong to user
        """
        client_id = request.query_params.get("client")
        
        if not client_id:
            return Response(
                {"detail": "Client ID is required as query parameter"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            client = self.get_client_object(client_id, request.user)
        except Exception:
            return Response(
                {"detail": "Client profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        contracts = Contract.objects.filter(client=client)
        serializer = ContractSerializer(contracts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def get_client_object(self, client_id, user):
        """
        Get client object and verify ownership.
        
        Args:
            client_id: UUID of the client
            user: Request user
            
        Returns:
            ClientProfile: ClientProfile object if ownership verified
            
        Raises:
            ClientProfile.DoesNotExist: If client doesn't exist or belongs to another user
        """
        from clients.models import ClientProfile
        client = ClientProfile.objects.get(id=client_id)
        
        if client.profile.user != user:
            raise ClientProfile.DoesNotExist
        
        return client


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
            Contract.DoesNotExist: If contract doesn't exist or belongs to another user
        """
        contract = Contract.objects.get(id=contract_id)
        
        if contract.client.profile.user != user:
            raise Contract.DoesNotExist
        
        return contract


class ContractCreateView(APIView):
    """
    API view for creating contract objects.
    
    Requires authenticated session and validates gig/client ownership.
    Returns 201 Created with contract data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body:
        {
            "gig": "uuid (required, must be active gig)",
            "status": "string (optional, default: Active)"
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
            Response: 403 Forbidden if gig/client validation fails
        """
        serializer = ContractCreateSerializer(
            data=request.data,
            context={"request": request}
        )
        
        if serializer.is_valid():
            gig = serializer.validated_data["gig"]
            
            # Check gig ownership
            if gig.talent.profile.user == request.user:
                return Response(
                    {"detail": "You cannot contract your own gig"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Get client profile for the user
            from clients.models import ClientProfile
            try:
                client = ClientProfile.objects.get(profile__user=request.user)
            except ClientProfile.DoesNotExist:
                return Response(
                    {"detail": "Client profile not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            contract = serializer.save(client=client)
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
            "status": "string (valid status choice)"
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
            contract = self.get_contract_object(contract_id, request.user)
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

    def get_contract_object(self, contract_id, user):
        """
        Get contract object and verify ownership.
        
        Args:
            contract_id: UUID of the contract
            user: Request user
            
        Returns:
            Contract: Contract object if ownership verified
            
        Raises:
            Contract.DoesNotExist: If contract doesn't exist or belongs to another user
        """
        contract = Contract.objects.get(id=contract_id)
        
        if contract.client.profile.user != user:
            raise Contract.DoesNotExist
        
        return contract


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
            Contract.DoesNotExist: If contract doesn't exist or belongs to another user
        """
        contract = Contract.objects.get(id=contract_id)
        
        if contract.client.profile.user != user:
            raise Contract.DoesNotExist
        
        return contract
