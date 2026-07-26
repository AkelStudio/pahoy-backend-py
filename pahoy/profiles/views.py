from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count
from rest_framework.permissions import IsAuthenticated

from .models import Profile
from .serializers import ProfileUpdateSerializer, ProfileViewSerializer


def _profile_with_gig_count(user):
    return Profile.objects.annotate(
        gig_count=Count("talentprofile__gig", distinct=True),
    ).get(user=user)


class ProfileView(APIView):
    """
    API view for retrieving authenticated user profile.
    
    Requires authenticated session. No request body needed.
    Returns 200 OK with profile data, 404 Not Found if profile
    doesn't exist, 401 Unauthorized if not authenticated.
    
    GET /api/profile/retrieve/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle profile retrieval request.
        
        Args:
            request: DRF Request object with authenticated user
            
        Returns:
            Response: 200 OK with profile data
            Response: 404 Not Found if profile doesn't exist
            Response: 401 Unauthorized if not authenticated
        """
        try:
            profile = _profile_with_gig_count(request.user)
            return Response(
                ProfileViewSerializer(profile).data,
                status=status.HTTP_200_OK
            )
        except Exception:
            return Response(
                {"detail": "Profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class ProfileUpdateView(APIView):
    """
    API view for updating authenticated user profile.
    
    Requires authenticated session. Partial updates supported.
    Returns 200 OK with updated profile data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body (all fields optional):
        {
            "first_name": "string (max 70 chars)",
            "last_name": "string (max 70 chars)",
            "birth_date": "YYYY-MM-DD",
            "bio": "string (max 500 chars)",
            "phone_number": "string (max 15 chars)",
            "document_id": "string (max 25 chars; required on first update)",
            "profile_pic": "image file",
            "onboarding_complete": "boolean; set automatically after required first update"
        }
    
    PATCH /api/profile/update/
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        """
        Handle profile update request.
        
        Args:
            request: DRF Request object with profile data
            
        Returns:
            Response: 200 OK with updated profile data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
        """
        try:
            profile = _profile_with_gig_count(request.user)
        except Exception:
            return Response(
                {"detail": "Profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = ProfileUpdateSerializer(
            profile,
            data=request.data,
            partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            profile = _profile_with_gig_count(request.user)
            return Response(
                ProfileViewSerializer(profile).data,
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
