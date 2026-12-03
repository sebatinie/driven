from channels.generic.websocket import AsyncJsonWebsocketConsumer

ROOM_USERS = {}

class OrderConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):
        self.order_id = self.scope["url_route"]["kwargs"]["order_id"]
        self.group_name = f"order_{self.order_id}"
        
        self.user = self.scope["user"].username

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        ROOM_USERS.setdefault(self.order_id, set()).add(self.user)

        await self.accept()

    async def disconnect(self, code):
        ROOM_USERS.setdefault(self.order_id, set()).discard(self.user)

        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )