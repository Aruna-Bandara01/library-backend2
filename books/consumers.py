import json
from channels.generic.websocket import AsyncWebsocketConsumer

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        print(f"WebSocket Connected: {self.channel_name}")
        await self.accept()
        await self.channel_layer.group_add("library_notifications", self.channel_name)

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("library_notifications", self.channel_name)

    async def send_notification(self, event):
        print(f"Sending notification: {event}")
        message = event['message']
        await self.send(text_data=json.dumps({
            'message': message
        }))
