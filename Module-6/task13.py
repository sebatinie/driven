import json
from channels.generic.websocket import AsyncWebsocketConsumer

VALID_STATUSES = {"pending", "shipped", "delivered"}


class OrderStatusConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = f"order_{self.scope['url_route']['kwargs']['orderId']}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def receive(self, text_data):
        # TODO: parse status and validate it
        # TODO: broadcast valid status or reply with error
        data = json.loads(text_data)
        status = data.get("status")

        if status not in VALID_STATUSES:
            await self.send(
                text_data=json.dumps({"error": "invalid status"})
            )
            return

        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "order_status",
                "status": status,
            },
        )

    async def order_status(self, event):
        await self.send(text_data=json.dumps({"status": event["status"]}))