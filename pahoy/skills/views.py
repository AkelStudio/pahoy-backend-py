from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from talents.models import TalentProfile
from .serializers import SkillCreateSerializer


class SkillCreateView(APIView):
    """
    API view for creating skill objects.
    
    Requires authenticated session and validates talent ownership.
    Returns 201 Created with skill data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body:
        {
            "talent": "uuid (TalentProfile ID)",
            "name": "string (required, max 200 chars)",
            "description": "string (max 1200 chars)",
            "proficiency": "1-5 (integer choice)",
            "years": "0,1,3,5,7 (integer choice)"
        }
    
    POST /api/skills/create/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Handle skill creation request.
        
        Args:
            request: DRF Request object with skill data
            
        Returns:
            Response: 201 Created with skill data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if talent doesn't belong to user
        """
        serializer = SkillCreateSerializer(
            data=request.data,
            context={"request": request}
        )
        
        if serializer.is_valid():
            talent = serializer.validated_data["talent"]
            
            if talent.profile.user != request.user:
                return Response(
                    {"detail": "You can only add skills to your own talent profile"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            skill = serializer.save()
            return Response(
                SkillCreateSerializer(skill).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
