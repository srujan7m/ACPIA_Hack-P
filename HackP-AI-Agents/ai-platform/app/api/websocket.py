"""
WebSocket Handler — Real-time event streaming
Uses polling for Upstash Redis (REST API doesn't support pub/sub)
"""

import json
import asyncio
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request
from typing import Dict, Set

logger = logging.getLogger(__name__)

websocket_router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections per investigation."""

    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, investigation_id: str):
        await websocket.accept()
        if investigation_id not in self.active_connections:
            self.active_connections[investigation_id] = set()
        self.active_connections[investigation_id].add(websocket)

    def disconnect(self, websocket: WebSocket, investigation_id: str):
        if investigation_id in self.active_connections:
            self.active_connections[investigation_id].discard(websocket)

    async def broadcast(self, investigation_id: str, message: dict):
        if investigation_id in self.active_connections:
            for connection in self.active_connections[investigation_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass


manager = ConnectionManager()


@websocket_router.websocket("/ws/{investigation_id}")
async def websocket_endpoint(websocket: WebSocket, investigation_id: str, request: Request):
    await manager.connect(websocket, investigation_id)

    storage = request.app.state.storage
    redis = storage.redis

    async def poll_events():
        """Poll Redis for new events and broadcast to WebSocket."""
        while True:
            try:
                events = await redis.get_events("pipeline:events", count=50)
                for event in events:
                    event_key = event.get("event_id") or json.dumps(event, sort_keys=True, default=str)
                    if event_key in seen_events:
                        continue
                    seen_events.add(event_key)
                    if event.get("investigation_id") == investigation_id:
                        await manager.broadcast(investigation_id, event)
                if len(seen_events) > 500:
                    seen_events.clear()
                await asyncio.sleep(0.5)  # Poll every 500ms
            except Exception as e:
                logger.error("Event poll error: %s", e)
                await asyncio.sleep(1)

    seen_events = set()
    poll_task = asyncio.create_task(poll_events())

    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)

            if msg.get("type") == "request.status":
                await websocket.send_json({
                    "type": "status",
                    "investigation_id": investigation_id,
                })
            elif msg.get("type") == "ping":
                await websocket.send_json({"type": "pong", "investigation_id": investigation_id})

    except WebSocketDisconnect:
        manager.disconnect(websocket, investigation_id)
        poll_task.cancel()
