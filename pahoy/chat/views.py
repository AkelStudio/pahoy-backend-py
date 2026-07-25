from rest_framework.views import APIView
from rest_framework.response import Response
from pahoy.pagination import PaginatedAPIView
from rest_framework import status, permissions
from .models import Message, ChatRoom
from .serializers import MessageSerializer, ChatRoomSerializer
from profiles.models import Profile


class ChatRoomListView(PaginatedAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Get the authenticated user's profile
        try:
            profile = Profile.objects.get(user=request.user)
        except Profile.DoesNotExist:
            return Response(
                {'detail': 'Profile not found for this user'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Get all chat rooms where the user is a participant
        rooms = ChatRoom.objects.filter(
            participants=profile
        ).prefetch_related('participants').order_by('-created_at', 'id')

        page = self.paginate_queryset(rooms)
        serializer = ChatRoomSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class MessageSyncView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, room_id):
        # Retrieve messages newer than the last message ID the client has
        last_message_id = request.query_params.get('after_id', 0)
        messages = Message.objects.filter(
            room_id=room_id,
            id__gt=last_message_id
        ).order_by('timestamp')

        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)

    def post(self, request, room_id):
        try:
            profile = Profile.objects.get(user=request.user)
        except Profile.DoesNotExist:
            return Response(
                {'detail': 'Profile not found for this user'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = MessageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(sender=profile, room_id=room_id)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)