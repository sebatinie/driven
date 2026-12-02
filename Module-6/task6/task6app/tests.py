from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator
from django.test import SimpleTestCase

from .consumers import publish_order_update
from .routing import websocket_urlpatterns
from channels.layers import get_channel_layer

application = URLRouter(websocket_urlpatterns)


class OrderConsumerTests(SimpleTestCase):
    async def open(self, order_id):
        c = WebsocketCommunicator(application, f"/ws/orders/{order_id}/")
        connected, _ = await c.connect()
        self.assertTrue(connected)
        return c

    async def test_only_matching_order_receives(self):
        seven, eight = await self.open(7), await self.open(8)
        self.assertTrue(await publish_order_update(get_channel_layer(), {"orderId": 7, "status": "shipped"}))
        self.assertEqual(await seven.receive_json_from(), {"type": "order.update", "status": "shipped"})
        self.assertTrue(await eight.receive_nothing())
        await seven.disconnect()
        await eight.disconnect()

    async def test_empty_or_missing_status_ignored(self):
        seven = await self.open(7)
        layer = get_channel_layer()
        for payload in ({"orderId": 7, "status": ""}, {"orderId": 7, "status": "  "},
                        {"orderId": 7, "status": None}, {"orderId": 7}, {"status": "x"}):
            self.assertFalse(await publish_order_update(layer, payload))
        self.assertTrue(await seven.receive_nothing())
        await seven.disconnect()
