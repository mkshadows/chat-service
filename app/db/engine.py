from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.logging import get_logger
from app.core.settings import settings
from app.db.utils import ensure_sqlite_directory

logger = get_logger(__name__)

ensure_sqlite_directory(settings.database_url)

engine: AsyncEngine = create_async_engine(
    settings.database_url,
    echo=settings.log_level == "DEBUG",
    future=True,
)


async def init_db() -> None:
    from app.db.base import Base
    import app.models  # noqa: F401
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("Database initialized")


async def close_db() -> None:
    await engine.dispose()
    logger.info("Database connections closed")
