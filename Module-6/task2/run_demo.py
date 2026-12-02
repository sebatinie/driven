"""One-command demo for Module 6 / Task 2.  Run:  python run_demo.py

Talks to ChatConsumer through Channels' WebsocketCommunicator (no server needed).
Browser version:  python manage.py runserver   ->  http://127.0.0.1:8000/
"""
import asyncio
import json
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["TASK_DB"] = ":memory:"

import django  # noqa: E402

django.setup()

from channels.testing import WebsocketCommunicator  # noqa: E402

from task2app.consumers import ChatConsumer  # noqa: E402


async def main():
    comm = WebsocketCommunicator(ChatConsumer.as_asgi(), "/ws/chat/")
    connected, _ = await comm.connect()
    assert connected

    await comm.send_to(text_data=json.dumps({"text": "   hello world   "}))
    reply = json.loads(await comm.receive_from(timeout=3))
    print("'   hello world   ' ->", reply)
    assert reply == {"user": "anonymous", "text": "hello world"}

    for blank in ({"text": ""}, {"text": "    "}, {"nope": 1}):
        await comm.send_to(text_data=json.dumps(blank))
    assert await comm.receive_nothing(timeout=0.3)
    print("empty / whitespace / missing text -> nothing sent back")

    await comm.send_to(text_data=json.dumps({"text": "y" * 350}))
    reply = json.loads(await comm.receive_from(timeout=3))
    print(f"350-char message -> {len(reply['text'])} chars sent")
    assert len(reply["text"]) == 200

    await comm.disconnect()
    print("\nTask 2: all checks passed")


asyncio.run(main())
