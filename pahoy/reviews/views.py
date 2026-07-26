from rest_framework.views import APIView
from rest_framework.response import Response
from pahoy.pagination import PaginatedAPIView
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db import models
from contracts.models import Contract
from .serializers import (
    ReviewSerializer,
    ReviewListSerializer,
    ReviewCreateSerializer,
    ReviewUpdateSerializer,
)
from .models import ContractCrossReview


class ReviewListView(PaginatedAPIView):
    """
    API view for listing review objects filtered by Gig.
    
    Requires authenticated session. Returns all reviews for a specific gig.
    Returns 200 OK with review list on success,
    401 Unauthorized if not authenticated, 404 Not Found if gig not found.
    
    GET /api/reviews/list/?gig=<gig_uuid>
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle review list request.
        
        Args:
            request: DRF Request object with gig UUID in query params
            
        Returns:
            Response: 200 OK with review list on success
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if gig not found
        """
        gig_id = request.query_params.get("gig")
        
        if not gig_id:
            return Response(
                {"detail": "Gig ID is required as query parameter"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reviews = ContractCrossReview.objects.select_related(
            "contract__client__profile__user",
            "contract__gig__talent__profile__user",
        ).filter(
            contract__gig__id=gig_id
        ).order_by("id")

        page = self.paginate_queryset(reviews)
        serializer = ReviewListSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class ReviewRetrieveView(APIView):
    """
    API view for retrieving a single review object.
    
    Requires authenticated session. Returns the requested review.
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
            Response: 404 Not Found if review doesn't exist
        """
        try:
            review = ContractCrossReview.objects.get(id=review_id)
            serializer = ReviewSerializer(review)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except ContractCrossReview.DoesNotExist:
            return Response(
                {"detail": "Review not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class ReviewUserListView(PaginatedAPIView):
    """
    API view for listing all review objects for the current user.
    
    Requires authenticated session. Returns all reviews where the user is either
    the client who created the contract or the talent who fulfilled the gig.
    Useful for users to view all their reviews across contracts.
    Returns 200 OK with review list on success,
    401 Unauthorized if not authenticated.
    
    Query params:
        - contract_id (optional): Filter by specific contract
        - min_client_satisfaction (optional): Filter by minimum client satisfaction (1-5)
        - min_talent_satisfaction (optional): Filter by minimum talent satisfaction (1-5)
    
    GET /api/reviews/my-reviews/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle review list request for current user.
        
        Args:
            request: DRF Request object with optional query parameters
            
        Returns:
            Response: 200 OK with filtered review list on success
            Response: 401 Unauthorized if not authenticated
            Response: 400 Bad Request on invalid filter parameters
        """
        # Get reviews where user is involved (as client or talent)
        from contracts.models import Contract
        reviews = ContractCrossReview.objects.filter(
            models.Q(contract__client__profile__user=request.user) |
            models.Q(contract__gig__talent__profile__user=request.user)
        )

        # Filter by contract_id if provided
        contract_id = request.query_params.get("contract_id")
        if contract_id:
            reviews = reviews.filter(contract__id=contract_id)

        # Filter by minimum client satisfaction if provided
        min_client_sat = request.query_params.get("min_client_satisfaction")
        if min_client_sat:
            try:
                min_sat = int(min_client_sat)
                if min_sat < 1 or min_sat > 5:
                    raise ValueError
                reviews = reviews.filter(client_satisfaction__gte=min_sat)
            except ValueError:
                return Response(
                    {"detail": "Invalid min_client_satisfaction value. Must be integer between 1-5"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Filter by minimum talent satisfaction if provided
        min_talent_sat = request.query_params.get("min_talent_satisfaction")
        if min_talent_sat:
            try:
                min_sat = int(min_talent_sat)
                if min_sat < 1 or min_sat > 5:
                    raise ValueError
                reviews = reviews.filter(talent_satisfaction__gte=min_sat)
            except ValueError:
                return Response(
                    {"detail": "Invalid min_talent_satisfaction value. Must be integer between 1-5"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        reviews = reviews.order_by("id")

        # Use ReviewListSerializer for cleaner list response with context
        page = self.paginate_queryset(reviews)
        serializer = ReviewListSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)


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
            "client_satisfaction": "1-5 (integer)"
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
            Response: 400 Bad Request if review already exists for contract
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
            
            # Check if review already exists for this contract
            if ContractCrossReview.objects.filter(contract=contract).exists():
                return Response(
                    {"detail": "Review already exists for this contract"},
                    status=status.HTTP_400_BAD_REQUEST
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
            Response: 403 Forbidden if user is not client or talent
            Response: 404 Not Found if review doesn't exist
        """
        try:
            review = ContractCrossReview.objects.get(id=review_id)
        except ContractCrossReview.DoesNotExist:
            return Response(
                {"detail": "Review not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Determine user role (client or talent)
        is_client = review.contract.client.profile.user == request.user
        is_talent = review.contract.gig.talent.profile.user == request.user
        
        if not (is_client or is_talent):
            return Response(
                {"detail": "You are not authorized to update this review"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Prepare update data based on user role
        update_data = {}
        
        # Check for unified fields (review, satisfaction)
        if "review" in request.data:
            if is_client:
                update_data["client_review"] = request.data["review"]
            elif is_talent:
                update_data["talent_review"] = request.data["review"]
        
        if "satisfaction" in request.data:
            if is_client:
                update_data["client_satisfaction"] = request.data["satisfaction"]
            elif is_talent:
                update_data["talent_satisfaction"] = request.data["satisfaction"]
        
        # Also allow direct field updates for backward compatibility
        if is_client:
            if "client_review" in request.data:
                update_data["client_review"] = request.data["client_review"]
            if "client_satisfaction" in request.data:
                update_data["client_satisfaction"] = request.data["client_satisfaction"]
        elif is_talent:
            if "talent_review" in request.data:
                update_data["talent_review"] = request.data["talent_review"]
            if "talent_satisfaction" in request.data:
                update_data["talent_satisfaction"] = request.data["talent_satisfaction"]
        
        if not update_data:
            return Response(
                {"detail": "No valid fields to update"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = ReviewUpdateSerializer(
            review,
            data=update_data,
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
        
        if not review:
            raise ContractCrossReview.DoesNotExist
        
        return review
