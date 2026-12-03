import json
from channels.generic.websocket import AsyncWebsocketConsumer


class OrderStatusConsumer(AsyncWebsocketConsumer):
    group_name = "orders"

    async def connect(self):
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Always leave the group when the socket closes
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def order_update(self, event):
        payload = {
            "order_id": event["order_id"],
            "status": event["status"]
        }

        # Send a JSON text frame
        await self.send(
            text_data=json.dumps(payload)
        )