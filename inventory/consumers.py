import json
from channels.generic.websocket import AsyncWebsocketConsumer

class InventoryConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # AUTHENTICATION CHECK
        self.user = self.scope["user"]
        
        if self.user.is_authenticated:
            # DEFINE THE PRIVATE CHANNEL
            self.group_name = f"user_{self.user.id}"

            # JOIN THE GROUP
            await self.channel_layer.group_add(
                self.group_name,
                self.channel_name
            )

            # Complete the connection with the browser
            await self.accept()
        else:
            # Reject anonymous users for security
            await self.close()

    async def disconnect(self, close_code):
        # When the user closes the tab, tell Redis to stop tracking them
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name
            )

    # This method is called when the Celery Worker sends a 'group_send'
    # with "type": "send_ui_update"
    async def send_ui_update(self, event):
        # Build the payload to send to the browser
        payload = event.copy()
        payload.pop('type', None)

        # Send it down the WebSocket pipe
        await self.send(text_data=json.dumps(payload))