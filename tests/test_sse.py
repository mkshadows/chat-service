import asyncio
import json

import httpx
import pytest
from app import main


async def read_next_event(stream):
    async for chunk in stream.aiter_text():
        for line in chunk.splitlines():
            if line.startswith("data:"):
                data = line[len("data:") :].strip()
                payload = json.loads(data)
                if payload.get("type") != "heartbeat":
                    return payload
    return None


@pytest.mark.asyncio
async def test_sse_receives_message_event(client: httpx.AsyncClient):
    convo = (await client.post("/api/v1/conversations", json={"type": "direct", "member_ids": ["u2"]})).json()
    conv_id = convo["id"]

    # subscribe directly to the event manager queue for the member
    from app.realtime import manager

    queue = await manager.event_manager.subscribe("u2")

    await client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        json={"content": "hey"},
        headers={"X-User-Id": "test-user"},
    )

    data = await asyncio.wait_for(queue.get(), timeout=5)
    payload = json.loads(data.split("data:")[1])
    assert payload["type"] == "message.new"
    assert payload["conversation_id"] == conv_id
