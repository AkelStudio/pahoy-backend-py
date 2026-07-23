from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from contracts.models import Contract
from .serializers import (
    ReviewSerializer,
    ReviewCreateSerializer,
    ReviewUpdateSerializer,
)
from .models import ContractCrossReview


class ReviewListView(APIView):
    """
    API view for listing review objects filtered by Contract.
    
    Requires authenticated session. Returns reviews for a specific contract.
    Returns 200 OK with review list on success,
    401 Unauthorized if not authenticated, 404 Not Found if contract not found.
    
    GET /api/reviews/list/?contract=<contract_uuid>
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle review list request.
        
        Args:
            request: DRF Request object with contract UUID in query params
            
        Returns:
            Response: 200 OK with review list on success
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if contract not found
            Response: 403 Forbidden if contract doesn't belong to user
        """
        contract_id = request.query_params.get("contract")
        
        if not contract_id:
            return Response(
                {"detail": "Contract ID is required as query parameter"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            contract = self.get_contract_object(contract_id, request.user)
        except Contract.DoesNotExist:
            return Response(
                {"detail": "Contract not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        try:
            review = ContractCrossReview.objects.get(contract=contract)
            serializer = ReviewSerializer(review)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except ContractCrossReview.DoesNotExist:
            return Response(
                {"detail": "Review not found"},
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


class ReviewRetrieveView(APIView):
    """
    API view for retrieving a single review object.
    
    Requires authenticated session and validates review ownership.
    Returns 200 OK with review data on success,
    401 Unauthorized if not authenticated, 404 Not Found if review not found.
    
    GET /api/reviews/retrieve/{review_id}/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, review_id):
        """
        Handle review retrieval request.
        
        Args:
            request: DRF Request object
            review_id: UUID of the review to retrieve
            
        Returns:
            Response: 200 OK with review data on success
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if review doesn't belong to user
            Response: 404 Not Found if review doesn't exist
        """
        try:
            review = self.get_review_object(review_id, request.user)
            serializer = ReviewSerializer(review)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except ContractCrossReview.DoesNotExist:
            return Response(
                {"detail": "Review not found"},
                status=status.HTTP_404_NOT_FOUND
            )

    def get_review_object(self, review_id, user):
        """
        Get review object and verify ownership via contract.
        
        Args:
            review_id: UUID of the review
            user: Request user
            
        Returns:
            ContractCrossReview: Review object if ownership verified
            
        Raises:
            ContractCrossReview.DoesNotExist: If review doesn't exist
        """
        review = ContractCrossReview.objects.get(id=review_id)
        contract = review.contract
        
        if contract.client.profile.user != user:
            raise ContractCrossReview.DoesNotExist
        
        return review


class ReviewCreateView(APIView):
    """
    API view for creating review objects.
    
    Requires authenticated session and validates contract ownership.
    Returns 201 Created with review data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body:
        {
            "contract": "uuid (required, must belong to user)",
            "client_review": "string (max 1200 chars)",
            "client_satisfaction": "1-5 (integer)",
            "talent_review": "string (max 1200 chars)",
            "talent_satisfaction": "1-5 (integer)"
        }
    
    POST /api/reviews/create/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Handle review creation request.
        
        Args:
            request: DRF Request object with review data
            
        Returns:
            Response: 201 Created with review data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if contract doesn't belong to user
        """
        serializer = ReviewCreateSerializer(
            data=request.data,
            context={"request": request}
        )
        
        if serializer.is_valid():
            contract = serializer.validated_data["contract"]
            
            # Check contract ownership
            if contract.client.profile.user != request.user:
                return Response(
                    {"detail": "You can only review contracts you have created"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            review = serializer.save()
            return Response(
                ReviewSerializer(review).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReviewUpdateView(APIView):
    """
    API view for updating review objects.
    
    Requires authenticated session and validates review ownership.
    Returns 200 OK with updated review data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body (all fields optional):
        {
            "client_review": "string (max 1200 chars)",
            "client_satisfaction": "1-5 (integer)",
            "talent_review": "string (max 1200 chars)",
            "talent_satisfaction": "1-5 (integer)"
        }
    
    PATCH /api/reviews/update/{review_id}/
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, review_id):
        """
        Handle review update request.
        
        Args:
            request: DRF Request object with review data
            review_id: UUID of the review to update
            
        Returns:
            Response: 200 OK with updated review data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if review doesn't belong to user
            Response: 404 Not Found if review doesn't exist
        """
        try:
            review = self.get_review_object(review_id, request.user)
        except ContractCrossReview.DoesNotExist:
            return Response(
                {"detail": "Review not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = ReviewUpdateSerializer(
            review,
            data=request.data,
            partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response(
                ReviewSerializer(review).data,
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_review_object(self, review_id, user):
        """
        Get review object and verify ownership via contract.
        
        Args:
            review_id: UUID of the review
            user: Request user
            
        Returns:
            ContractCrossReview: Review object if ownership verified
            
        Raises:
            ContractCrossReview.DoesNotExist: If review doesn't exist
        """
        review = ContractCrossReview.objects.get(id=review_id)
        contract = review.contract
        
        if contract.client.profile.user != user:
            raise ContractCrossReview.DoesNotExist
        
        return review


class ReviewDeleteView(APIView):
    """
    API view for deleting review objects.
    
    Requires authenticated session and validates review ownership.
    Returns 204 No Content on success,
    401 Unauthorized if not authenticated.
    
    DELETE /api/reviews/delete/{review_id}/
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, review_id):
        """
        Handle review deletion request.
        
        Args:
            request: DRF Request object
            review_id: UUID of the review to delete
            
        Returns:
            Response: 204 No Content on success
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if review doesn't belong to user
            Response: 404 Not Found if review doesn't exist
        """
        try:
            review = self.get_review_object(review_id, request.user)
            review.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except ContractCrossReview.DoesNotExist:
            return Response(
                {"detail": "Review not found"},
                status=status.HTTP_404_NOT_FOUND
            )

    def get_review_object(self, review_id, user):
        """
        Get review object and verify ownership via contract.
        
        Args:
            review_id: UUID of the review
            user: Request user
            
        Returns:
            ContractCrossReview: Review object if ownership verified
            
        Raises:
            ContractCrossReview.DoesNotExist: If review doesn't exist
        """
        review = ContractCrossReview.objects.get(id=review_id)
        contract = review.contract
        
        if contract.client.profile.user != user:
            raise ContractCrossReview.DoesNotExist
        
        return review
