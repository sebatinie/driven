"""
Original code - problems found and fixed:

  1. publish() only skipped `status is None`, so an EMPTY status ("") was still broadcast to the
     group (the receiving handler dropped it, but only after wasting a group_send per
     subscriber). The spec says empty OR missing -> ignore, so use a truthiness check up front.
  2. publish() read payload['orderId'] / payload['status'] with [] and crashed with KeyError
     on malformed payloads; now uses .get() and ignores payloads without an orderId.
  3. Handler name and group_send "type" did not follow the Channels convention. A message
     with type "order.update" is routed to the method order_update (dots -> underscores),
     matching the outgoing client message type "order.update".
  4. Whitespace-only statuses ("   ") count as empty.
  5. publish() lived only on the consumer instance, which nothing outside a connection can
     call. The logic now sits in publish_order_update(channel_layer, payload) so a view, a
     signal or a task can broadcast; the method remains as a thin wrapper.
"""
from channels.generic.websocket import AsyncJsonWebsocketConsumer


def _clean_status(value):
    if isinstance(value, str):
        value = value.strip()
    return value or None


async def publish_order_update(channel_layer, payload):
    """Send {"orderId": 7, "status": "shipped"} to group order_7. Returns True if sent."""
    order_id = payload.get("orderId")
    status = _clean_status(payload.get("status"))
    if order_id is None or not status:
        return False
    await channel_layer.group_send(
        f"order_{order_id}",
        {"type": "order.update", "status": status},
    )
    return True


class OrderConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.order_id = self.scope["url_route"]["kwargs"]["order_id"]
        self.group_name = f"order_{self.order_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    # Handles group messages of type "order.update"
    async def order_update(self, event):
        status = _clean_status(event.get("status"))
        if not status:  # defence in depth: never forward an empty status
            return
        await self.send_json({"type": "order.update", "status": status})

    async def publish(self, payload):
        return await publish_order_update(self.channel_layer, payload)
