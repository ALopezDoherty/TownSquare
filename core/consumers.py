import json
from channels.generic.websocket import AsyncWebsocketConsumer

"""
For debugging purposes

class EchoConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        print("✅ EchoConsumer.connect() called")
        await self.accept()
        await self.send(text_data=json.dumps({"status": "connected"}))

    async def receive(self, text_data):
        await self.send(text_data=json.dumps({"echo": text_data}))
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Message, Household

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Get the logged-in user
        self.user = self.scope["user"]

        # If not logged in, reject the connection
        if not self.user.is_authenticated:
            await self.close()
            return

        # Get the household ID from the URL (e.g., /ws/chat/1/)
        self.household_id = self.scope['url_route']['kwargs']['household_id']
        self.room_group_name = f"chat_{self.household_id}"

        # Check if the user actually belongs to this household
        if not await self.is_household_member():
            await self.close()
            return

        # Join the WebSocket group (so messages can be broadcast to everyone in the household)
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        # Accept the connection
        await self.accept()

    async def disconnect(self, close_code):
        # Leave the group when the user closes the chat
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    # Receive a message from the browser
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_content = data['message']

        # Save the message to the database (async wrapper)
        saved_message = await self.save_message(message_content)

        # Broadcast the message to the whole household
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',          # must match a method name
                'message': message_content,
                'sender': self.user.username,
                'timestamp': saved_message.timestamp.strftime("%I:%M %p"),
                'message_id': saved_message.id,
            }
        )

    # This method is called for every message sent to the group
    async def chat_message(self, event):
        # Send the message to the browser
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'sender': event['sender'],
            'timestamp': event['timestamp'],
            'message_id': event['message_id'],
        }))

    @database_sync_to_async
    def save_message(self, content):
        # Synchronous database operation wrapped as async
        household = Household.objects.get(id=self.household_id)
        return Message.objects.create(
            household=household,
            sender=self.user,
            content=content
        )

    @database_sync_to_async
    def is_household_member(self):
        try:
            return self.user.userprofile.household_id == int(self.household_id)
        except:
            return False