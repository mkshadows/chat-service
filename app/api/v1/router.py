from fastapi import APIRouter

from app.api.v1 import conversations, events, messages

router = APIRouter()
router.include_router(conversations.router, tags=["Conversations"])
router.include_router(messages.router, tags=["Messages"])
router.include_router(events.router, tags=["Events"])
