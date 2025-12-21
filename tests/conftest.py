import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app import main
from app.api import deps
from app.api.v1 import events, messages
from app.db.base import Base
from app.db.session import get_db
from app.schemas import CurrentUser
from app.realtime.manager import EventManager


engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def override_get_db():
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def override_current_user(x_user_id: str | None = None) -> CurrentUser:
    user_id = x_user_id or "test-user"
    return CurrentUser(id=user_id, username=None)


@pytest_asyncio.fixture(autouse=True, scope="function")
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest_asyncio.fixture(autouse=True, scope="function")
async def overrides(monkeypatch):
    test_manager = EventManager(heartbeat_seconds=1)
    monkeypatch.setattr(messages, "event_manager", test_manager)
    monkeypatch.setattr(events, "event_manager", test_manager)
    monkeypatch.setattr("app.realtime.manager.event_manager", test_manager, raising=False)

    main.app.dependency_overrides[get_db] = override_get_db

    async def override_user(x_user_id: str | None = None):
        return await override_current_user(x_user_id)

    main.app.dependency_overrides[deps.get_current_user] = override_user
    yield
    main.app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=main.app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        c._asgi_transport = transport
        yield c
