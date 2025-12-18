"""Application settings and configuration."""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/chat.db",
        description="Database connection URL",
    )

    # Application
    base_url: str = Field(
        default="http://localhost:8000",
        description="Base URL for the API",
    )
    api_v1_prefix: str = Field(
        default="/api/v1",
        description="API version 1 prefix",
    )
    environment: str = Field(
        default="development",
        description="Application environment",
    )

    # JWT Authentication
    jwt_secret: str = Field(
        default="your-super-secret-jwt-key-change-this-in-production-32-chars-min",
        description="Secret key for JWT signing",
    )
    jwt_algorithm: str = Field(
        default="HS256",
        description="JWT signing algorithm",
    )
    jwt_access_token_expire_minutes: int = Field(
        default=10080,  # 7 days
        description="JWT token expiration time in minutes",
    )

    # Optional: public/private key for JWT
    jwt_public_key: Optional[str] = Field(
        default=None,
        description="Path to JWT public key (for RS256)",
    )
    jwt_private_key: Optional[str] = Field(
        default=None,
        description="Path to JWT private key (for RS256)",
    )

    # Server-Sent Events (SSE)
    sse_heartbeat_seconds: int = Field(
        default=30,
        description="SSE heartbeat interval in seconds",
    )
    sse_timeout_seconds: int = Field(
        default=300,
        description="SSE connection timeout in seconds",
    )

    # Message constraints
    message_max_len: int = Field(
        default=4000,
        description="Maximum message content length",
    )
    message_page_size: int = Field(
        default=50,
        description="Default page size for message history",
    )

    # Conversation settings
    max_group_members: int = Field(
        default=100,
        description="Maximum members in a group conversation",
    )

    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level",
    )

    # CORS
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="Allowed CORS origins",
    )

    # Redis (optional - for scaling)
    redis_url: Optional[str] = Field(
        default=None,
        description="Redis connection URL",
    )
    redis_enabled: bool = Field(
        default=False,
        description="Enable Redis for pub/sub",
    )

    # Rate limiting (optional)
    rate_limit_enabled: bool = Field(
        default=False,
        description="Enable rate limiting",
    )
    rate_limit_per_minute: int = Field(
        default=60,
        description="Requests per minute limit",
    )


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance.
    
    Using lru_cache ensures we only load settings once.
    """
    return Settings()


# Convenience export
settings = get_settings()
