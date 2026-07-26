from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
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
        try:
            gig_owner = gig.talent.profile.user
        except ObjectDoesNotExist:
            return Response(
                {'gig': ['Gig owner could not be resolved.']},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if gig_owner.id == request.user.id:
            return Response(
                {'gig': ['You cannot create a chat room for your own Gig.']},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            room, created = ChatRoom.objects.get_or_create(
                gig=gig,
                client_user=request.user,
                defaults={
                    'name': serializer.validated_data.get('name', ''),
                },
            )
            room.participants.add(request.user, gig_owner)

        response_serializer = ChatRoomSerializer(
            ChatRoom.objects.select_related(
                'client_user',
                'gig',
            ).prefetch_related('participants').get(pk=room.pk)
        )
        return Response(
            response_serializer.data,
            status=(
                status.HTTP_201_CREATED
                if created
                else status.HTTP_200_OK
            ),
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
