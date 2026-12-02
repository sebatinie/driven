"""One-command demo for Module 6 / Task 6.  Run:  python run_demo.py

Browser version:  python manage.py runserver  ->  http://127.0.0.1:8000/
(or: curl -X POST localhost:8000/publish/ -d '{"orderId": 7, "status": "shipped"}')
"""
import asyncio
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["TASK_DB"] = ":memory:"

import django  # noqa: E402

django.setup()

from channels.layers import get_channel_layer  # noqa: E402
from channels.routing import URLRouter  # noqa: E402
from channels.testing import WebsocketCommunicator  # noqa: E402

from task6app.consumers import publish_order_update  # noqa: E402
from task6app.routing import websocket_urlpatterns  # noqa: E402

application = URLRouter(websocket_urlpatterns)


async def main():
    layer = get_channel_layer()
    seven = WebsocketCommunicator(application, "/ws/orders/7/")
    eight = WebsocketCommunicator(application, "/ws/orders/8/")
    assert (await seven.connect())[0] and (await eight.connect())[0]

    sent = await publish_order_update(layer, {"orderId": 7, "status": "shipped"})
    msg = await seven.receive_json_from(timeout=3)
    print("publish {'orderId': 7, 'status': 'shipped'} ->", sent, "| order 7 got:", msg)
    assert sent and msg == {"type": "order.update", "status": "shipped"}
    assert await eight.receive_nothing(timeout=0.3)
    print("order 8 listener received nothing (correct group isolation)")

    for payload in ({"orderId": 7, "status": ""}, {"orderId": 7, "status": None}, {"orderId": 7}):
        assert await publish_order_update(layer, payload) is False
    assert await seven.receive_nothing(timeout=0.3)
    print("empty / None / missing status -> ignored, nothing delivered")

    await seven.disconnect()
    await eight.disconnect()
    print("\nTask 6: all checks passed")


asyncio.run(main())
