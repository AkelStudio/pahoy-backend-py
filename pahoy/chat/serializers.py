from rest_framework import serializers
from .models import Message, ChatRoom


class ChatRoomSerializer(serializers.ModelSerializer):
    participant_names = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = [
            'id',
            'name',
            'participants',
            'participant_names',
            'last_message',
            'contract',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['created_at']

    def get_participant_names(self, obj):
        return list(obj.participants.values_list('user__username', flat=True))

    def get_last_message(self, obj):
        last_msg = obj.messages.order_by('-timestamp').first()
        if last_msg:
            return {
                'id': last_msg.id,
                'content': last_msg.content,
                'timestamp': last_msg.timestamp,
                'sender': last_msg.sender_id,
            }
        return None


class MessageSerializer(serializers.ModelSerializer):
    sender_username = serializers.ReadOnlyField(source='sender.user.username')

    class Meta:
        model = Message
        fields = [
            'id',
            'room',
            'sender',
            'sender_username',
            'content',
            'attachment',
            'timestamp'
            ]
        read_only_fields = ['sender', 'timestamp']
