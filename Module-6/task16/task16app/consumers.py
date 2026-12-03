from channels.generic.websocket import AsyncJsonWebsocketConsumer


class OrderConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.group_name = "orders"

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def order_update(self, event):
        """
        Handles events sent to the group:
        {
            "type": "order.update",
            "order_id": 42,
            "status": "shipped"
        }
        """

        status = event.get("status")

        # Do not send anything if status is missing or empty
        if not status:
            return

        await self.send_json({
            "order_id": event.get("order_id"),
            "status": status
        })