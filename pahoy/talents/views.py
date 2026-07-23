from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db import models
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D

from profiles.models import Profile

from .serializers import TalentSerializer


class TalentSearchView(APIView):
    """
    API view for searching talent profile objects by client location.
    
    Requires authenticated session. Searches talents within a distance radius
    from the client's location.
    Uses the user's registered location by default, but allows overriding
    with latitude and longitude parameters.
    Returns 200 OK with talent list on success,
    401 Unauthorized if not authenticated.
    
    Query params:
        - latitude (optional): Client's latitude (overrides registered location)
        - longitude (optional): Client's longitude (overrides registered location)
        - distance (optional): Max distance in km (default: 50)
    
    GET /api/talents/search/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle talent search request.
        
        Args:
            request: DRF Request object with query parameters
            
        Returns:
            Response: 200 OK with filtered talent list on success
            Response: 400 Bad Request if required params missing
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if user location not registered
        """
        # Get parameters from query params
        latitude = request.query_params.get("latitude")
        longitude = request.query_params.get("longitude")
        distance_km = request.query_params.get("distance", 50)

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
            
            # Filter talents within distance
            talents = (
                Profile.objects.filter(
                    talentprofile__isnull=False
                )
                .annotate(
                    distance=Distance("user__location", client_point)
                )
                .filter(
                    user__location__dwithin=(
                        client_point,
                        D(km=dist)
                    )
                )
                .order_by("distance")
            )
            
            serializer = TalentSerializer(talents, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except ValueError:
            return Response(
                {"detail": "Invalid distance value"},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception:
            return Response(
                {"detail": "Error searching talents"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
