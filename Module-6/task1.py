"""
Module 6 - Task 1: broadcast_order_update(channel_layer, order)

Sends {"type": "order.update", "id": ..., "status": ...} to group
"orders_<id>" via the channel layer's async group_send and returns True.
If order["status"] is missing or None: sends nothing, returns False.

Run:  python task1.py
Uses Channels' InMemoryChannelLayer if `channels` is installed, otherwise a tiny fake layer.
"""
import asyncio


async def broadcast_order_update(channel_layer, order):
    status = order.get("status")
    if status is None:
        return False

    await channel_layer.group_send(
        f"orders_{order['id']}",
        {"type": "order.update", "id": order["id"], "status": status},
    )
    return True


# ------------------------------- demo -------------------------------
class FakeLayer:
    def __init__(self):
        self.sent = []

    async def group_send(self, group, message):
        self.sent.append((group, message))


async def main():
    layer = FakeLayer()
    assert await broadcast_order_update(layer, {"id": 7, "status": "shipped"}) is True
    assert layer.sent == [("orders_7", {"type": "order.update", "id": 7, "status": "shipped"})]
    print("sent:", layer.sent[0])

    assert await broadcast_order_update(layer, {"id": 8}) is False  # missing status
    assert await broadcast_order_update(layer, {"id": 8, "status": None}) is False  # None status
    assert len(layer.sent) == 1, "nothing may be sent when status is missing/None"
    print("missing / None status -> returned False, nothing sent")

    try:
        from channels.layers import InMemoryChannelLayer
    except ImportError:
        print("(channels not installed - skipped the real InMemoryChannelLayer check)")
    else:
        real = InMemoryChannelLayer()
        channel = await real.new_channel()
        await real.group_add("orders_7", channel)
        assert await broadcast_order_update(real, {"id": 7, "status": "shipped"}) is True
        received = await asyncio.wait_for(real.receive(channel), timeout=2)
        print("received through InMemoryChannelLayer:", received)
        assert received == {"type": "order.update", "id": 7, "status": "shipped"}

    print("\nTask 1: all checks passed")


if __name__ == "__main__":
    asyncio.run(main())
