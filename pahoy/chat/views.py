from rest_framework import generics, permissions
from .models import Message, ChatRoom
from .serializers import MessageSerializer

class MessageHistoryView(generics.ListAPIView):
    """Fetch paginated message history for a specific chat room."""
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        room_id = self.kwargs['room_id']
        # Ensure user belongs to the room
        return Message.objects.filter(room_id=room_id, room__participants=self.request.user)