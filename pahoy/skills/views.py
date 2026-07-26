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
    SkillViewSerializer,
    SkillUserListSerializer,
    SkillSearchSerializer,
    SkillListSerializer,
    SkillUpdateSerializer,
    SkillCreateSerializer,
)
from .models import Skill


class SkillListView(PaginatedAPIView):
    """
    API view for listing skill objects filtered by TalentProfile.
    
    Requires authenticated session. Returns skills for a specific talent.
    Returns 200 OK with skill list on success,
    401 Unauthorized if not authenticated, 404 Not Found if talent not found.
    
    GET /api/skills/list/?talent=<talent_uuid>
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle skill list request.
        
        Args:
            request: DRF Request object with talent UUID in query params
            
        Returns:
            Response: 200 OK with skill list on success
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
            talent = self.get_talent_object(talent_id)
        except TalentProfile.DoesNotExist:
            return Response(
                {"detail": "Talent profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        skills = Skill.objects.filter(talent=talent).order_by("id")
        page = self.paginate_queryset(skills)
        serializer = SkillListSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def get_talent_object(self, talent_id):
        """
        Get talent object.
        
        Args:
            talent_id: UUID of the talent
            
        Returns:
            TalentProfile: TalentProfile object
            
        Raises:
            TalentProfile.DoesNotExist: If talent doesn't exists
        """
        talent = TalentProfile.objects.get(id=talent_id)
        
        if not talent:
            raise TalentProfile.DoesNotExist
        
        return talent


class SkillView(APIView):
    """
    API view for retrieving skill objects.
    
    Requires authenticated session
    Returns 200 OK with skill data on success,
    401 Unauthorized if not authenticated.
    
    GET /api/skills/retrieve/{skill_id}/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, skill_id):
        """
        Handle skill retrieval request.
        
        Args:
            request: DRF Request object
            skill_id: UUID of the skill to retrieve
            
        Returns:
            Response: 200 OK with skill data on success
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if skill doesn't belong to user
            Response: 404 Not Found if skill doesn't exist
        """
        try:
            skill = self.get_skill_object(skill_id)
            return Response(
                SkillViewSerializer(skill).data,
                status=status.HTTP_200_OK
            )
        except Skill.DoesNotExist:
            return Response(
                {"detail": "Skill not found"},
                status=status.HTTP_404_NOT_FOUND
            )

    def get_skill_object(self, skill_id):
        """
        Get skill object and verify ownership.
        
        Args:
            skill_id: UUID of the skill
            
        Returns:
            Skill: Skill object
            
        Raises:
            Skill.DoesNotExist: If skill doesn't exist
        """
        skill = Skill.objects.get(id=skill_id)
        
        if not skill:
            raise Skill.DoesNotExist
        
        return skill


class SkillDeleteView(APIView):
    """
    API view for deleting skill objects.
    
    Requires authenticated session and validates talent ownership.
    Returns 204 No Content on success,
    401 Unauthorized if not authenticated.
    
    DELETE /api/skills/delete/{skill_id}/
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, skill_id):
        """
        Handle skill deletion request.
        
        Args:
            request: DRF Request object
            skill_id: UUID of the skill to delete
            
        Returns:
            Response: 204 No Content on success
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if skill doesn't belong to user
            Response: 404 Not Found if skill doesn't exist
        """
        try:
            skill = self.get_skill_object(skill_id, request.user)
            skill.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Skill.DoesNotExist:
            return Response(
                {"detail": "Skill not found"},
                status=status.HTTP_404_NOT_FOUND
            )

    def get_skill_object(self, skill_id, user):
        """
        Get skill object and verify ownership.
        
        Args:
            skill_id: UUID of the skill
            user: Request user
            
        Returns:
            Skill: Skill object if ownership verified
            
        Raises:
            Skill.DoesNotExist: If skill doesn't exist
        """
        skill = Skill.objects.get(id=skill_id)
        
        if skill.talent.profile.user != user:
            raise Skill.DoesNotExist
        
        return skill


class SkillUpdateView(APIView):
    """
    API view for updating skill objects.
    
    Requires authenticated session and validates talent ownership.
    Returns 200 OK with updated skill data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body (all fields optional):
        {
            "name": "string (max 200 chars)",
            "description": "string (max 1200 chars)",
            "proficiency": "1-5 (integer choice)",
            "years": "0,1,3,5,7 (integer choice)"
        }
    
    PATCH /api/skills/update/{skill_id}/
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, skill_id):
        """
        Handle skill update request.
        
        Args:
            request: DRF Request object with skill data
            skill_id: UUID of the skill to update
            
        Returns:
            Response: 200 OK with updated skill data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
            Response: 403 Forbidden if skill doesn't belong to user
            Response: 404 Not Found if skill doesn't exist
        """
        try:
            skill = self.get_skill_object(skill_id, request.user)
        except Skill.DoesNotExist:
            return Response(
                {"detail": "Skill not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = SkillUpdateSerializer(
            skill,
            data=request.data,
            partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response(
                SkillUpdateSerializer(skill).data,
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_skill_object(self, skill_id, user):
        """
        Get skill object and verify ownership.
        
        Args:
            skill_id: UUID of the skill
            user: Request user
            
        Returns:
            Skill: Skill object if ownership verified
            
        Raises:
            Skill.DoesNotExist: If skill doesn't exist
        """
        skill = Skill.objects.get(id=skill_id)
        
        if skill.talent.profile.user != user:
            raise Skill.DoesNotExist
        
        return skill


class SkillSearchView(PaginatedAPIView):
    """
    API view for searching skill objects by location and keywords.
    
    Requires authenticated session. Searches skills within a distance radius
    from the client's location, filtering by name/description keywords and proficiency.
    Uses the user's registered location by default, but allows overriding
    with latitude and longitude parameters.
    Returns 200 OK with skill list on success,
    401 Unauthorized if not authenticated.
    
    Query params:
        - latitude (optional): Client's latitude (overrides registered location)
        - longitude (optional): Client's longitude (overrides registered location)
        - distance (optional): Max distance in km (default: 50)
        - search (optional): Keywords for name/description
        - proficiency (optional): Filter by proficiency level (1-5)
    
    GET /api/skills/search/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle skill search request.
        
        Args:
            request: DRF Request object with query parameters
            
        Returns:
            Response: 200 OK with filtered skill list on success
            Response: 400 Bad Request if required params missing
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if user location not registered
        """
        # Get parameters from query params
        latitude = request.query_params.get("latitude")
        longitude = request.query_params.get("longitude")
        distance_km = request.query_params.get("distance", 5)
        search_query = request.query_params.get("search")
        proficiency = request.query_params.get("proficiency")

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
            
            # Filter skills within distance
            skills = Skill.objects.annotate(
                distance=Distance("talent__profile__user__location", client_point)
            ).filter(
                talent__profile__user__is_anonymous=False,
                talent__profile__user__location__dwithin=(
                    client_point,
                    D(km=dist)
                )
            )
            
            # Apply text search if provided
            if search_query:
                skills = skills.filter(
                    models.Q(name__icontains=search_query) |
                    models.Q(description__icontains=search_query)
                )
            
            # Apply proficiency filter if provided
            if proficiency:
                skills = skills.filter(proficiency=proficiency)
            
            skills = skills.order_by("distance", "id")

            page = self.paginate_queryset(skills)
            serializer = SkillSearchSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
            
        except ValueError:
            return Response(
                {"detail": "Invalid distance value"},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception:
            return Response(
                {"detail": "Error searching skills"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SkillUserListView(PaginatedAPIView):
    """
    API view for listing all skill objects for the current user.
    
    Requires authenticated session. Returns all skills from the user's talent profile.
    Useful for talent dashboards to view all their skills.
    Returns 200 OK with skill list on success,
    401 Unauthorized if not authenticated.
    
    GET /api/skills/my-skills/
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle skill list request for current user.
        
        Args:
            request: DRF Request object
            
        Returns:
            Response: 200 OK with filtered skill list on success
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if user has no talent profile
        """
        # Get user's talent profile
        from talents.models import TalentProfile
        try:
            talent = TalentProfile.objects.get(profile__user=request.user)
        except TalentProfile.DoesNotExist:
            return Response(
                {"detail": "Talent profile not found for current user"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Filter skills by user's talent
        skills = Skill.objects.filter(talent=talent).order_by("id")
        
        # Use SkillUserListSerializer for cleaner list response
        page = self.paginate_queryset(skills)
        serializer = SkillUserListSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class SkillCreateView(APIView):
    """
    API view for creating skill objects for the current user.
    
    Requires authenticated session. Creates a skill for the user's own talent profile.
    Returns 201 Created with skill data on success,
    400 Bad Request on validation error, 401 Unauthorized if not authenticated.
    
    Request body:
        {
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
        Handle skill creation request for current user.
        
        Args:
            request: DRF Request object with skill data
            
        Returns:
            Response: 201 Created with skill data on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
            Response: 404 Not Found if user has no talent profile
        """
        serializer = SkillCreateSerializer(
            data=request.data,
            context={"request": request}
        )
        
        if serializer.is_valid():
            # Get user's talent profile automatically
            from talents.models import TalentProfile
            try:
                talent = TalentProfile.objects.get(profile__user=request.user)
            except TalentProfile.DoesNotExist:
                return Response(
                    {"detail": "Talent profile not found for current user"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            skill = serializer.save(talent=talent)
            return Response(
                SkillCreateSerializer(skill).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
