"""Database engine configuration."""

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.logging import get_logger
from app.core.settings import settings
from app.db.utils import ensure_sqlite_directory

logger = get_logger(__name__)

ensure_sqlite_directory(settings.database_url)

# Create async engine
engine: AsyncEngine = create_async_engine(
    settings.database_url,
    echo=settings.log_level == "DEBUG",  # Log SQL queries in debug mode
    future=True,
)


async def init_db() -> None:
    """Initialize database (create tables if they don't exist).
    
    Note: In production, use Alembic migrations instead.
    """
    from app.db.base import Base
    import app.models  # noqa: F401
    
    async with engine.begin() as conn:
        # In production, use Alembic migrations
        # This is only for development convenience
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("Database initialized")


async def close_db() -> None:
    """Close database connections."""
    await engine.dispose()
    logger.info("Database connections closed")
