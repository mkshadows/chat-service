from fastapi import APIRouter

from app.api.v1 import conversations

router = APIRouter()
router.include_router(conversations.router, tags=["Conversations"])
