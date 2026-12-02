import json

from channels.generic.websocket import WebsocketConsumer

MAX_LENGTH = 200


class ChatConsumer(WebsocketConsumer):
    username = "anonymous"

    def connect(self):
        self.accept()

    def receive(self, text_data=None, bytes_data=None):
        # Binary frames / empty frames: nothing to do.
        if not text_data:
            return

        # Malformed JSON, or JSON that isn't an object, is ignored rather than crashing the socket.
        try:
            data = json.loads(text_data)
        except ValueError:
            return
        if not isinstance(data, dict):
            return

        text = data.get("text")
        if not isinstance(text, str):
            return

        text = text.strip()
        if not text:  # empty or whitespace-only -> send nothing back
            return

        self.send(text_data=json.dumps({"user": self.username, "text": text[:MAX_LENGTH]}))
