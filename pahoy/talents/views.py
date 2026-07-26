from rest_framework.response import Response
from pahoy.pagination import PaginatedAPIView
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D
from .models import TalentProfile
from .serializers import TalentSerializer


class TalentSearchView(PaginatedAPIView):
    """
    API view for searching talent profile objects by client location.

    Requires authenticated session. Searches talents within a distance
    radius from the client's location. Uses the user's registered
    location by default, but allows overriding with latitude and
    longitude parameters.

    Query params:
        latitude - Client's latitude (overrides registered location)
        longitude - Client's longitude (overrides registered location)
        distance - Max distance in km (default: 50)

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
        latitude = request.query_params.get("latitude")
        longitude = request.query_params.get("longitude")
        distance_km = request.query_params.get("distance", 5)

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
            user_location = request.user.location

            if not user_location:
                return Response(
                    {
                        "detail": (
                            "User location not registered. "
                            "Please provide latitude and longitude parameters."
                        )
                    },
                    status=status.HTTP_404_NOT_FOUND
                )
            lat = user_location.y
            lon = user_location.x

        try:
            dist = float(distance_km)

            client_point = Point(lon, lat, srid=4326)

            talents = TalentProfile.objects.filter(
                profile__user__is_anonymous=False,
                profile__user__location__dwithin=(
                    client_point,
                    D(km=dist)
                )
            ).annotate(
                distance=Distance("profile__user__location", client_point)
            ).order_by("distance", "id")

            page = self.paginate_queryset(talents)
            serializer = TalentSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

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
