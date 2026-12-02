"""
Module 6 - Task 5 (multiple choice): answer is A

    async def order_update(self, event):
        self.send(text_data=event["status"])      # <-- missing `await`

Calling an async function without await only creates a coroutine object. It
never runs, so nothing reaches the browser (Python warns "coroutine ... was
never awaited").

Run:  python task5.py   (pure asyncio demo)
"""
import asyncio
import gc
import warnings


class FakeConsumer:
    """Mimics AsyncWebsocketConsumer.send(): an async method that 'writes to the socket'."""

    def __init__(self):
        self.wire = []

    async def send(self, text_data):
        self.wire.append(text_data)

    async def order_update_bug(self, event):
        self.send(text_data=event["status"])  # BUG: no await

    async def order_update_fixed(self, event):
        await self.send(text_data=event["status"])


async def main():
    event = {"status": "shipped"}

    buggy = FakeConsumer()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        await buggy.order_update_bug(event)
        gc.collect()
    print("buggy : data on the wire =", buggy.wire)
    print("buggy : warning          =", [str(w.message) for w in caught])
    assert buggy.wire == []

    fixed = FakeConsumer()
    await fixed.order_update_fixed(event)
    print("fixed : data on the wire =", fixed.wire)
    assert fixed.wire == ["shipped"]

    print(
        "\nAnswer: A\n"
        "B is wrong: accept() before/after group_add is not what breaks delivery.\n"
        "C is wrong: group names may contain digits (user_<id> is the standard pattern).\n"
        "D is wrong: 'order.update' maps to handler order_update (dots become underscores);\n"
        "            the handler here is already named correctly."
    )
    print("\nTask 5: all checks passed")


if __name__ == "__main__":
    asyncio.run(main())
