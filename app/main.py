"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.constants import ERROR_INTERNAL, STATUS_CODE_MAP
from app.core.logging import get_logger, setup_logging
from app.core.settings import settings

# Setup logging
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan manager.
    
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting Chat Service...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Database: {settings.database_url}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Chat Service...")


# Create FastAPI application
app = FastAPI(
    title="Chat Service",
    description="Real-time messaging service with HTTP + SSE",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint.
    
    Returns the service status and version.
    """
    return {
        "status": "healthy",
        "service": "chat-service",
        "version": "0.1.0",
        "environment": settings.environment,
    }


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "service": "chat-service",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
        "api": settings.api_v1_prefix,
    }


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    """Handle uncaught exceptions.
    
    Logs the error and returns a generic error response.
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=STATUS_CODE_MAP.get(ERROR_INTERNAL, 500),
        content={
            "error": ERROR_INTERNAL,
            "message": "An internal error occurred. Please try again later.",
        },
    )


# Import and include routers (will add later)
# from app.api import conversations, messages, events
# app.include_router(
#     conversations.router,
#     prefix=settings.api_v1_prefix,
#     tags=["Conversations"],
# )
