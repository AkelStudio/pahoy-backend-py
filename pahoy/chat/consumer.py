import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Message, ChatRoom


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_text = data['message']
        user = self.scope['user']

        # Save to database asynchronously
        saved_message = await self.save_message(user, self.room_id, message_text)

        # Broadcast message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message_text,
                'sender': user.username,
                'timestamp': str(saved_message.timestamp)
            }
        )

    # Receive message from room group
    async def chat_message(self, event):
        # Send message to WebSocket client
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def save_message(self, user, room_id, content):
        return Message.objects.create(sender=user, room_id=room_id, content=content)