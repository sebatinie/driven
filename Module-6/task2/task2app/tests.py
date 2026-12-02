import json

from channels.testing import WebsocketCommunicator
from django.test import SimpleTestCase

from .consumers import ChatConsumer


class ChatConsumerTests(SimpleTestCase):
    async def connect(self):
        communicator = WebsocketCommunicator(ChatConsumer.as_asgi(), "/ws/chat/")
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        return communicator

    async def test_echo_is_stripped(self):
        c = await self.connect()
        await c.send_to(text_data=json.dumps({"text": "  hello  "}))
        self.assertEqual(json.loads(await c.receive_from()), {"user": "anonymous", "text": "hello"})
        await c.disconnect()

    async def test_blank_messages_send_nothing(self):
        c = await self.connect()
        for payload in ({"text": ""}, {"text": "   \n\t "}, {}):
            await c.send_to(text_data=json.dumps(payload))
        await c.send_to(text_data="not json")
        self.assertTrue(await c.receive_nothing())
        await c.disconnect()

    async def test_truncates_to_200_chars(self):
        c = await self.connect()
        await c.send_to(text_data=json.dumps({"text": "x" * 500}))
        reply = json.loads(await c.receive_from())
        self.assertEqual(reply["text"], "x" * 200)
        await c.disconnect()
