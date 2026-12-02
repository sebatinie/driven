"""
Module 6 - Task 8 (multiple choice): answer is C

Awaiting self.send() in a loop of 500 msgs/s makes one consumer do all the
work serially, and one slow client stalls the loop. Publish ONCE with
channel_layer.group_send (e.g. from a background task) and let the channel
layer fan the message out to every consumer in the group; each consumer's own
handler writes to its own socket concurrently. The client protocol is unchanged.

Run:  python task8.py   (uses Channels' InMemoryChannelLayer if installed)
"""
import asyncio

try:
    from channels.layers import InMemoryChannelLayer
except ImportError:
    InMemoryChannelLayer = None


async def demo_with_channels():
    layer = InMemoryChannelLayer()
    channels = [await layer.new_channel() for _ in range(3)]
    for ch in channels:
        await layer.group_add("order_feed", ch)

    # ONE publish call...
    await layer.group_send("order_feed", {"type": "order.update", "status": "shipped"})

    # ...is delivered to every member of the group.
    received = [await asyncio.wait_for(layer.receive(ch), timeout=2) for ch in channels]
    print("one group_send reached", len(received), "consumers:", received[0])
    assert all(m == {"type": "order.update", "status": "shipped"} for m in received)


async def demo_timing():
    """Illustration only (simulated 50 ms client writes), not a real benchmark."""
    clients, delay = 10, 0.05

    async def slow_send():
        await asyncio.sleep(delay)

    start = asyncio.get_running_loop().time()
    for _ in range(clients):  # per-message send loop: one after another
        await slow_send()
    serial = asyncio.get_running_loop().time() - start

    start = asyncio.get_running_loop().time()
    await asyncio.gather(*(slow_send() for _ in range(clients)))  # fan-out: each consumer writes itself
    fanned = asyncio.get_running_loop().time() - start
    print(f"serial loop: {serial:.2f}s   concurrent fan-out: {fanned:.2f}s   (simulated)")
    assert fanned < serial


async def main():
    if InMemoryChannelLayer:
        await demo_with_channels()
    else:
        print("(channels not installed - skipping the live channel-layer demo)")
    await demo_timing()
    print(
        "\nAnswer: C\n"
        "A is wrong: async_to_sync inside an async loop is the wrong direction and can deadlock.\n"
        "B is wrong: sending is network I/O, not ORM work; a thread pool per send adds overhead.\n"
        "D is wrong: a longer timeout hides slow clients instead of improving throughput."
    )
    print("\nTask 8: all checks passed")


if __name__ == "__main__":
    asyncio.run(main())
