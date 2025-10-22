# ecommerce/consumers.py

import json
from channels.generic.websocket import AsyncWebsocketConsumer

class OrderNotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # We create a unique group name based on the user ID for private notifications
        self.user_id = str(self.scope["user"].id)
        self.order_group_name = f'order_{self.user_id}'

        # Join group
        await self.channel_layer.group_add(
            self.order_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Leave group
        await self.channel_layer.group_discard(
            self.order_group_name,
            self.channel_name
        )

    # Receive message from WebSocket (not required for this assignment, but useful)
    async def receive(self, text_data):
        pass # Not implementing incoming messages for simplicity

    # Receive message from channel layer (This is the notification method)
    async def order_update(self, event):
        message = event['message']
        
        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'order_status_update',
            'data': message
        }))