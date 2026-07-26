from rest_framework import serializers
from contracts.models import Contract
from gigs.models import Gig

from .models import Message, ChatRoom


class ChatRoomCreateSerializer(serializers.ModelSerializer):
    gig = serializers.PrimaryKeyRelatedField(
        queryset=Gig.objects.select_related(
            'talent__profile__user'
        ).all(),
        required=True,
    )

    class Meta:
        model = ChatRoom
        fields = ['name', 'gig']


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
            'client_user',
            'gig',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['created_at', 'client_user']

    def get_participant_names(self, obj):
        return list(obj.participants.values_list('username', flat=True))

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


class MessageCreateSerializer(serializers.ModelSerializer):
    contract = serializers.PrimaryKeyRelatedField(
        queryset=Contract.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Message
        fields = ['contract', 'content', 'attachment']

    def validate(self, attrs):
        contract = attrs.get('contract')
        room = self.context.get('room')
        if contract is not None and room is not None:
            if contract.gig_id != room.gig_id:
                raise serializers.ValidationError({
                    'contract': 'Contract must belong to the room Gig.',
                })
        return attrs


class MessageSerializer(serializers.ModelSerializer):
    sender_username = serializers.ReadOnlyField(source='sender.username')

    class Meta:
        model = Message
        fields = [
            'id',
            'room',
            'contract',
            'sender',
            'sender_username',
            'content',
            'attachment',
            'timestamp'
            ]
        read_only_fields = ['room', 'sender', 'timestamp']
