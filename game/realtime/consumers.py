"""
Placeholder WebSocket consumer module for future multiplayer support.

This file intentionally avoids importing Django Channels to keep the
starter project dependency-light. Replace stubs with AsyncWebsocketConsumer
when adding realtime gameplay.
"""


class GameRoomConsumer:
    def connect(self):
        return {"status": "not_implemented", "message": "WebSocket consumer scaffold only."}

    def receive(self, text_data=None, bytes_data=None):
        return {"status": "not_implemented", "message": "Realtime handling to be added later."}

    def disconnect(self, close_code):
        return {"status": "closed", "code": close_code}
