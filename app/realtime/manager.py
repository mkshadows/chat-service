import asyncio
import json
import time

from app.core.constants import SSE_EVENT_HEARTBEAT
from app.core.settings import settings


class EventManager:
    def __init__(self, heartbeat_seconds: int = 30) -> None:
        self._heartbeat = heartbeat_seconds
        self._connections: dict[str, set[asyncio.Queue[str]]] = {}
        self._lock = asyncio.Lock()

    async def subscribe(self, user_id: str) -> asyncio.Queue[str]:
        queue: asyncio.Queue[str] = asyncio.Queue()
        async with self._lock:
            self._connections.setdefault(user_id, set()).add(queue)
        return queue

    async def unsubscribe(self, user_id: str, queue: asyncio.Queue[str]) -> None:
        async with self._lock:
            queues = self._connections.get(user_id)
            if not queues:
                return
            queues.discard(queue)
            if not queues:
                self._connections.pop(user_id, None)

    async def publish(self, user_ids: list[str], payload: dict) -> None:
        data = f"data: {json.dumps(payload, default=str)}\n\n"
        async with self._lock:
            targets = [list(self._connections.get(user_id, ())) for user_id in user_ids]
        for queues in targets:
            for queue in queues:
                try:
                    queue.put_nowait(data)
                except asyncio.QueueFull:
                    pass

    def heartbeat(self) -> str:
        payload = {"type": SSE_EVENT_HEARTBEAT, "timestamp": int(time.time())}
        return f"data: {json.dumps(payload)}\n\n"


event_manager = EventManager(settings.sse_heartbeat_seconds)
