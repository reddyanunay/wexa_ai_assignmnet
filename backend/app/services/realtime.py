import logging
from collections import defaultdict
from typing import DefaultDict

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self._org_connections: DefaultDict[str, set[WebSocket]] = defaultdict(set)
        self._dashboard_connections: DefaultDict[str, set[WebSocket]] = defaultdict(set)

    async def connect_org(self, org_id: str, ws: WebSocket) -> None:
        await ws.accept()
        self._org_connections[org_id].add(ws)

    async def connect_dashboard(self, dashboard_id: str, ws: WebSocket) -> None:
        await ws.accept()
        self._dashboard_connections[dashboard_id].add(ws)

    def disconnect(self, ws: WebSocket) -> None:
        for connections in self._org_connections.values():
            connections.discard(ws)
        for connections in self._dashboard_connections.values():
            connections.discard(ws)

    async def broadcast_to_org(self, org_id: str, payload: dict) -> None:
        dead: list[WebSocket] = []
        for ws in list(self._org_connections.get(org_id, [])):
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)

    async def broadcast_to_dashboard(self, dashboard_id: str, payload: dict) -> None:
        dead: list[WebSocket] = []
        for ws in list(self._dashboard_connections.get(dashboard_id, [])):
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)


manager = ConnectionManager()
