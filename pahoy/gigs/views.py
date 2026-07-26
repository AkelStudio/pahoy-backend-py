from rest_framework.views import APIView
from rest_framework.response import Response
from pahoy.pagination import PaginatedAPIView
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from django.db import models
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D

from talents.models import TalentProfile
from .serializers import (
    GigSerializer,
    GigRetrieveSerializer,
    GigListSerializer,
    GigCreateSerializer,
    GigUpdateSerializer,
)
from .models import Gig


class GigListView(PaginatedAPIView):
    """
    API view for listing gig objects filtered by TalentProfile.
    
    Requires authenticated session. Returns gigs for a specific talent.
    Returns 200 OK with gig list on success,
    401 Unauthorized if not authenticated, 404 Not Found if talent not found.
    
    GET /api/gigs/list/?talent=<talent_uuid>
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle gig list request.
        
        Args:
            request: DRF Request object with talent UUID in query params
            
        Returns:
            Response: 200 OK with gig list on success
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if talent not found
            Response: 403 Forbidden if talent doesn't belong to user
        """
        talent_id = request.query_params.get("talent")
        
        if not talent_id:
            return Response(
                {"detail": "Talent ID is required as query parameter"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            talent = self.get_talent_object(talent_id, request.user)
        except TalentProfile.DoesNotExist:
            return Response(
                {"detail": "Talent profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        gigs = Gig.objects.filter(talent=talent).order_by("id")
        page = self.paginate_queryset(gigs)
        serializer = GigSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def get_talent_object(self, talent_id, user):
        """
        Get talent object and verify ownership.
        
        Args:
            talent_id: UUID of the talent
            user: Request user
            
        Returns:
            TalentProfile: TalentProfile object if ownership verified
            
        Raises:
            TalentProfile.DoesNotExist: If talent doesn't exist or belongs to another user
        """
        talent = TalentProfile.objects.get(id=talent_id)
        
        if talent.profile.user != user:
            raise TalentProfile.DoesNotExist
        
        return talent


class GigRetrieveView(APIView):
    """
    API view for retrieving a single gig object.
    
    Requires authenticated session. Returns the requested gig without ownership validation.
    Returns 200 OK with gig data on success,
    401 Unauthorized if not authenticated, 404 Not Found if gig not found.
    
    GET /api/gigs/retrieve/{gig_id}/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, gig_id):
        """
        Handle gig retrieval request.
        
        Args:
            request: DRF Request object
            gig_id: UUID of the gig to retrieve
            
        Returns:
            Response: 200 OK with gig data on success
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if gig doesn't exist
        """
        try:
            gig = Gig.objects.select_related(
                "talent__profile__user"
            ).get(id=gig_id)
            serializer = GigRetrieveSerializer(gig)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Gig.DoesNotExist:
            return Response(
                {"detail": "Gig not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class GigCreateView(APIView):
    """
    API view for creating gig objects.
    
    Requires authenticated session and validates talent ownership.
    Returns 201 Created with gig data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body:
        {
            "name": "string (required, max 255 chars)",
            "description": "string (required)",
            "gig_front_img": "image",
            "gig_secong_img": "image",
            "gig_third_img": "image",
            "price": "decimal (required, positive)",
            "price_type": "choice of Fijo, Horas",
            "is_active": "boolean (optional, default: true)",
            "tags": {}
        }
    
    POST /api/gigs/create/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Handle gig creation request.
        
        Args:
            request: DRF Request object with gig data
            
        Returns:
            Response: 201 Created with gig data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if user has no talent profile
        """
        serializer = GigCreateSerializer(
            data=request.data,
            context={"request": request}
        )
        
        if serializer.is_valid():
            from talents.models import TalentProfile
            try:
                talent = TalentProfile.objects.get(profile__user=request.user)
            except TalentProfile.DoesNotExist:
                return Response(
                    {"detail": "Talent profile not found for current user"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            gig = serializer.save(talent=talent)
            return Response(
                GigSerializer(gig).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class GigUpdateView(APIView):
    """
    API view for updating gig objects.
    
    Requires authenticated session and validates gig ownership.
    Returns 200 OK with updated gig data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body (all fields optional):
        {
            "name": "string (max 255 chars)",
            "description": "string",
            "gig_front_img": "image",
            "gig_secong_img": "image",
            "gig_third_img": "image",
            "price": "decimal (required, positive)",
            "price_type": "choice of Fijo, Horas",
            "is_active": "boolean",
            "tags": {}
        }
    
    PATCH /api/gigs/update/{gig_id}/
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, gig_id):
        """
        Handle gig update request.
        
        Args:
            request: DRF Request object with gig data
            gig_id: UUID of the gig to update
            
        Returns:
            Response: 200 OK with updated gig data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if gig doesn't belong to user
            Response: 404 Not Found if gig doesn't exist
        """
        try:
            gig = self.get_gig_object(gig_id, request.user)
        except Gig.DoesNotExist:
            return Response(
                {"detail": "Gig not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = GigUpdateSerializer(
            gig,
            data=request.data,
            partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response(
                GigSerializer(gig).data,
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_gig_object(self, gig_id, user):
        """
        Get gig object and verify ownership.
        
        Args:
            gig_id: UUID of the gig
            user: Request user
            
        Returns:
            Gig: Gig object if ownership verified
            
        Raises:
            Gig.DoesNotExist: If gig doesn't exist or belongs to another user
        """
        gig = Gig.objects.get(id=gig_id)
        
        if gig.talent.profile.user != user:
            raise Gig.DoesNotExist
        
        return gig


class GigUserListView(PaginatedAPIView):
    """
    API view for listing all gig objects for the current user.
    
    Requires authenticated session. Returns all gigs created by the user's
    talent profile. Useful for talent dashboards to view all their gigs.
    Returns 200 OK with gig list on success,
    401 Unauthorized if not authenticated.
    
    Query params:
        - is_active (optional): Filter by active status (true/false)
    
    GET /api/gigs/my-gigs/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle gig list request for current user.
        
        Args:
            request: DRF Request object with optional query parameters
            
        Returns:
            Response: 200 OK with filtered gig list on success
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if user has no talent profile
        """
        # Get user's talent profile
        try:
            from talents.models import TalentProfile
            talent = TalentProfile.objects.get(profile__user=request.user)
        except TalentProfile.DoesNotExist:
            return Response(
                {"detail": "Talent profile not found for current user"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Filter gigs by user's talent
        gigs = Gig.objects.filter(talent=talent)

        # Filter by active status if provided
        is_active = request.query_params.get("is_active")
        if is_active is not None:
            if is_active.lower() == "true":
                gigs = gigs.filter(is_active=True)
            elif is_active.lower() == "false":
                gigs = gigs.filter(is_active=False)
            else:
                return Response(
                    {"detail": "Invalid is_active value. Use 'true' or 'false'"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        gigs = gigs.order_by("id")

        # Use GigListSerializer for cleaner list response
        page = self.paginate_queryset(gigs)
        serializer = GigListSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class GigSearchView(PaginatedAPIView):
    """
    API view for searching gig objects by client location.
    
    Requires authenticated session. Searches gigs within a distance radius
    from the client's location, filtering by name/description keywords.
    Uses the user's registered location by default, but allows overriding
    with latitude and longitude parameters.
    Returns 200 OK with gig list on success,
    401 Unauthorized if not authenticated.
    
    Query params:
        - latitude (optional): User/Client's latitude (overrides registered location)
        - longitude (optional): User/Client's longitude (overrides registered location)
        - distance (optional): Max distance in km (default: 50)
        - search (optional): Keywords for name/description
    
    GET /api/gigs/search/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle gig search request.
        
        Args:
            request: DRF Request object with query parameters
            
        Returns:
            Response: 200 OK with filtered gig list on success
            Response: 400 Bad Request if required params missing
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if user location not registered
        """
        # Get parameters from query params
        latitude = request.query_params.get("latitude")
        longitude = request.query_params.get("longitude")
        distance_km = request.query_params.get("distance", 5)
        search_query = request.query_params.get("search")

        # Use registered location or override with provided coordinates
        if latitude and longitude:
            try:
                lat = float(latitude)
                lon = float(longitude)
            except ValueError:
                return Response(
                    {"detail": "Invalid latitude or longitude"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            # Use user's registered location
            user_location = request.user.location
            if not user_location:
                return Response(
                    {"detail": "User location not registered. Please provide latitude and longitude parameters."},
                    status=status.HTTP_404_NOT_FOUND
                )
            lat = user_location.y
            lon = user_location.x

        try:
            dist = float(distance_km)
            
            # Create client point
            client_point = Point(lon, lat, srid=4326)
            
            # Filter gigs within distance
            gigs = (
                Gig.objects.filter(
                    is_active=True,
                    talent__profile__user__is_anonymous=False
                )
                .annotate(
                    distance=Distance(
                        "talent__profile__user__location",
                        client_point
                    )
                )
                .filter(
                    talent__profile__user__location__dwithin=(
                        client_point,
                        D(km=dist)
                    )
                )
                .order_by("distance", "id")
            )
            
            # Apply text search if provided
            if search_query:
                gigs = gigs.filter(
                    models.Q(name__icontains=search_query) |
                    models.Q(description__icontains=search_query)
                )
            
            page = self.paginate_queryset(gigs)
            serializer = GigSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
            
        except ValueError:
            return Response(
                {"detail": "Invalid distance value"},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception:
            return Response(
                {"detail": "Error searching gigs"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class GigDeleteView(APIView):
    """
    API view for deleting gig objects.
    
    Requires authenticated session and validates gig ownership.
    Returns 204 No Content on success,
    401 Unauthorized if not authenticated.
    
    DELETE /api/gigs/delete/{gig_id}/
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, gig_id):
        """
        Handle gig deletion request.
        
        Args:
            request: DRF Request object
            gig_id: UUID of the gig to delete
            
        Returns:
            Response: 204 No Content on success
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if gig doesn't belong to user
            Response: 404 Not Found if gig doesn't exist
        """
        try:
            gig = self.get_gig_object(gig_id, request.user)
            gig.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Gig.DoesNotExist:
            return Response(
                {"detail": "Gig not found"},
                status=status.HTTP_404_NOT_FOUND
            )

    def get_gig_object(self, gig_id, user):
        """
        Get gig object and verify ownership.
        
        Args:
            gig_id: UUID of the gig
            user: Request user
            
        Returns:
            Gig: Gig object if ownership verified
            
        Raises:
            Gig.DoesNotExist: If gig doesn't exist or belongs to another user
        """
        gig = Gig.objects.get(id=gig_id)
        
        if gig.talent.profile.user != user:
            raise Gig.DoesNotExist
        
        return gig
