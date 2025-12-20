import asyncio

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from app.api.deps import get_current_user
from app.core.settings import settings
from app.realtime import event_manager
from app.schemas import CurrentUser

router = APIRouter()


@router.get("/events")
async def stream_events(
    request: Request,
    user: CurrentUser = Depends(get_current_user),
):
    queue = await event_manager.subscribe(user.id)

    async def event_generator():
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    data = await asyncio.wait_for(queue.get(), timeout=settings.sse_heartbeat_seconds)
                except asyncio.TimeoutError:
                    data = event_manager.heartbeat()
                yield data
        finally:
            await event_manager.unsubscribe(user.id, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
