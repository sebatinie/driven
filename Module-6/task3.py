from channels.generic.websocket import AsyncJsonWebsocketConsumer


class OrderUpdatesConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):
        # Set the group name from the store id
        self.store_id = self.scope["url_route"]["kwargs"]["store_id"]
        self.group_name = f"orders_{self.store_id}"

        # Join the group and accept the connection
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave the group
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def order_update(self, event):
        # Send only order_id and status to the client
        await self.send_json({
            "order_id": event["order_id"],
            "status": event["status"]
        })