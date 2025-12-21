import httpx
import pytest


@pytest.mark.asyncio
async def test_conversation_create_and_list(client: httpx.AsyncClient):
    resp = await client.post("/api/v1/conversations", json={"type": "direct", "member_ids": ["u2"]})
    assert resp.status_code == 201
    convo = resp.json()
    assert convo["type"] == "direct"

    resp = await client.get("/api/v1/conversations")
    assert resp.status_code == 200
    items = resp.json()
    assert any(c["id"] == convo["id"] for c in items)


@pytest.mark.asyncio
async def test_send_and_history(client: httpx.AsyncClient):
    convo = (await client.post("/api/v1/conversations", json={"type": "direct", "member_ids": ["u2"]})).json()
    conv_id = convo["id"]

    resp = await client.post(f"/api/v1/conversations/{conv_id}/messages", json={"content": "hello"})
    assert resp.status_code == 201
    message = resp.json()
    assert message["content"] == "hello"

    resp = await client.get(f"/api/v1/conversations/{conv_id}/messages")
    assert resp.status_code == 200
    page = resp.json()
    assert page["items"][0]["id"] == message["id"]
