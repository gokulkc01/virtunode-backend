from typing import Dict
from fastapi import WebSocket
import asyncio

class WebSocketManager:
    def __init__(self):
        self._connections: Dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self._connections[session_id] = websocket

    def disconnect(self, session_id: str):
        self._connections.pop(session_id, None)

    async def send(self, session_id: str, message: dict):
        ws = self._connections.get(session_id)
        if ws:
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(session_id)

    async def broadcast_output(self, session_id: str, line: str):
        await self.send(session_id, {
            "type": "output",
            "line": line
        })

    async def broadcast_status(self, session_id: str, status: str):
        await self.send(session_id, {
            "type": "status",
            "status": status
        })

    async def broadcast_error(self, session_id: str, error: str):
        await self.send(session_id, {
            "type": "error",
            "line": error
        })

# Single global instance
manager = WebSocketManager()
