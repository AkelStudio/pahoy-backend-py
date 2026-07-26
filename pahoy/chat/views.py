from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from pahoy.pagination import PaginatedAPIView
from rest_framework import status, permissions
from .models import Message, ChatRoom
from .serializers import (
    ChatRoomCreateSerializer,
    ChatRoomSerializer,
    MessageCreateSerializer,
    MessageSerializer,
)


class ChatRoomCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChatRoomCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        gig = serializer.validated_data['gig']
        room = ChatRoom.objects.create(
            name=serializer.validated_data.get('name', ''),
            client_user=request.user,
            gig=gig,
        )
        room.participants.add(request.user, gig.talent.profile.user)

        response_serializer = ChatRoomSerializer(
            ChatRoom.objects.select_related(
                'client_user',
                'gig',
            ).prefetch_related('participants').get(pk=room.pk)
        )
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class ChatRoomListView(PaginatedAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Get all chat rooms where the authenticated user is a participant
        rooms = ChatRoom.objects.filter(
            participants=request.user
        ).select_related(
            'client_user',
            'gig',
        ).prefetch_related('participants').order_by('-created_at', 'id')

        page = self.paginate_queryset(rooms)
        serializer = ChatRoomSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class MessageSyncView(PaginatedAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def _get_member_room(self, request, room_id):
        return get_object_or_404(
            ChatRoom.objects.filter(participants=request.user),
            id=room_id,
        )

    def get(self, request, room_id):
        room = self._get_member_room(request, room_id)
        messages = Message.objects.filter(
            room=room,
        ).select_related('sender').order_by('-timestamp', '-id')

        page = self.paginate_queryset(messages)
        serializer = MessageSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def post(self, request, room_id):
        room = self._get_member_room(request, room_id)
        serializer = MessageCreateSerializer(
            data=request.data,
            context={'room': room},
        )
        if serializer.is_valid():
            message = serializer.save(sender=request.user, room=room)
            return Response(
                MessageSerializer(message).data,
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
