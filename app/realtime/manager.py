import asyncio
import json
import time

import redis.asyncio as redis

from app.core.constants import SSE_EVENT_HEARTBEAT
from app.core.settings import settings


class EventManager:
    def __init__(self, heartbeat_seconds: int = 30, use_redis: bool = False, redis_url: str | None = None) -> None:
        self._heartbeat = heartbeat_seconds
        self._connections: dict[str, set[asyncio.Queue[str]]] = {}
        self._lock = asyncio.Lock()
        self._redis_enabled = bool(use_redis and redis_url)
        self._redis_url = redis_url
        self._redis = None
        self._pubsub = None
        self._channel = "chat-events"
        self._redis_task: asyncio.Task | None = None

    async def _ensure_redis(self) -> None:
        if not self._redis_enabled or self._redis:
            return
        self._redis = redis.from_url(self._redis_url, decode_responses=True)
        self._pubsub = self._redis.pubsub()
        await self._pubsub.subscribe(self._channel)
        self._redis_task = asyncio.create_task(self._redis_listener())

    async def _redis_listener(self) -> None:
        while True:
            message = await self._pubsub.get_message(ignore_subscribe_messages=True, timeout=1)
            if not message:
                await asyncio.sleep(0.01)
                continue
            try:
                payload = json.loads(message["data"])
                await self._fanout(payload.get("user_ids", []), payload.get("payload", {}))
            except Exception:
                continue

    async def _fanout(self, user_ids: list[str], payload: dict) -> None:
        data = f"data: {json.dumps(payload, default=str)}\n\n"
        async with self._lock:
            targets = [list(self._connections.get(user_id, ())) for user_id in user_ids]
        for queues in targets:
            for queue in queues:
                try:
                    queue.put_nowait(data)
                except asyncio.QueueFull:
                    pass

    async def subscribe(self, user_id: str) -> asyncio.Queue[str]:
        await self._ensure_redis()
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
        await self._fanout(user_ids, payload)
        if self._redis_enabled and self._redis:
            await self._redis.publish(
                self._channel,
                json.dumps({"user_ids": user_ids, "payload": payload}, default=str),
            )

    def heartbeat(self) -> str:
        payload = {"type": SSE_EVENT_HEARTBEAT, "timestamp": int(time.time())}
        return f"data: {json.dumps(payload)}\n\n"


event_manager = EventManager(
    settings.sse_heartbeat_seconds,
    settings.redis_enabled,
    settings.redis_url,
)
