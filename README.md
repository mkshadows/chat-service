# Chat Service (HTTP + SSE)

A real-time chat service built with FastAPI featuring HTTP endpoints for messaging and Server-Sent Events (SSE) for real-time delivery.

## Features

### V1 (Portfolio-Ready)

-   ✅ Create and join conversations (direct & group)
-   ✅ Send messages via HTTP POST
-   ✅ Receive messages in real-time via SSE
-   ✅ Persist messages in database (SQLite)
-   ✅ Fetch message history with pagination
-   ✅ JWT authentication

### V1.1 (Planned)

-   🔄 Online presence tracking (Redis)
-   🔄 Typing indicators
-   🔄 Read receipts

## Architecture

```
┌─────────────┐     HTTP      ┌─────────────┐
│   Client    │◄──────────────►│   FastAPI   │
│             │                │    (API)    │
└─────────────┘                └──────┬──────┘
       ▲                              │
       │                              ▼
       │                       ┌──────────────┐
       │         SSE           │  SQLAlchemy  │
       └───────────────────────│  (Async DB)  │
                               └──────────────┘
```

## API Endpoints (Planned)

### Authentication

-   `POST /api/v1/auth/register` - Register new user
-   `POST /api/v1/auth/login` - Login and get JWT

### Conversations

-   `GET /api/v1/conversations` - List user's conversations
-   `POST /api/v1/conversations` - Create new conversation
-   `POST /api/v1/conversations/{id}/join` - Join a group conversation

### Messages

-   `GET /api/v1/conversations/{id}/messages` - Get message history (paginated)
-   `POST /api/v1/conversations/{id}/messages` - Send a message

### Real-time

-   `GET /api/v1/events` - SSE endpoint for real-time events

## Event Types

Real-time events delivered via SSE:

```json
{
    "type": "message.new",
    "conversation_id": "uuid",
    "timestamp": "ISO8601",
    "data": {
        "id": "message-uuid",
        "sender_id": "user-uuid",
        "content": "Hello!",
        "created_at": "ISO8601"
    }
}
```

Other event types:

-   `conversation.join` - When a user joins a conversation
-   `presence.update` - User online/offline status (V1.1)
-   `typing` - Typing indicators (V1.1)

## Tech Stack

-   **Framework**: FastAPI 0.125+
-   **Database**: SQLite (async via aiosqlite) + SQLAlchemy
-   **Migrations**: Alembic
-   **Auth**: JWT (PyJWT)
-   **Real-time**: Server-Sent Events (SSE)
-   **Scaling** (optional): Redis Pub/Sub for multi-instance fanout
-   **Testing**: pytest + pytest-asyncio + httpx

## Quick Start

### Prerequisites

-   Python 3.11 or 3.12
-   [uv](https://docs.astral.sh/uv/) package manager

### Local Development

```bash
# Clone the repository
git clone <repo-url>
cd chat-service

# Install dependencies with uv
uv sync

# Copy environment template
cp .env.example .env

# Run database migrations
uv run alembic upgrade head

# Start the development server
uv run uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

API documentation:

-   Swagger UI: `http://localhost:8000/docs`
-   ReDoc: `http://localhost:8000/redoc`

### Docker

```bash
# Build and run with docker-compose
docker-compose up --build

# Or run just the API
docker build -t chat-service .
docker run -p 8000:8000 chat-service
```

## Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=app --cov-report=html

# Run specific test file
uv run pytest tests/api/test_messages.py -v
```

## Project Structure

```
chat-service/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── core/                # Configuration, settings, constants
│   ├── db/                  # Database engine, session, base
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas (request/response)
│   ├── repos/               # Repository layer (data access)
│   ├── services/            # Business logic layer
│   ├── api/                 # API routes/endpoints
│   ├── realtime/            # SSE manager & event handling
│   └── utils/               # Utility functions
├── migrations/              # Alembic migrations
├── tests/                   # Test suite
│   ├── unit/               # Unit tests
│   └── integration/        # Integration tests
├── .env.example            # Environment variables template
├── pyproject.toml          # Project dependencies (uv)
├── Dockerfile              # Container image
└── docker-compose.yml      # Multi-service orchestration
```

## Environment Variables

See `.env.example` for all configuration options:

-   `DATABASE_URL` - SQLite database file path
-   `JWT_SECRET` - Secret key for JWT signing
-   `SSE_HEARTBEAT_SECONDS` - SSE heartbeat interval
-   `MESSAGE_MAX_LEN` - Maximum message length

## Design Decisions

See [DESIGN_DECISIONS.md](./DESIGN_DECISIONS.md) for detailed architectural choices:

-   Why SSE over WebSockets
-   Handling disconnects and heartbeats
-   Pagination strategy
-   Scaling with Redis Pub/Sub

## Development Roadmap

-   [x] Project setup with uv
-   [x] FastAPI app structure
-   [x] Database models & migrations
-   [x] Repository & service layers
-   [ ] HTTP endpoints
-   [ ] SSE real-time delivery
-   [ ] Authentication & authorization
-   [ ] Testing suite
-   [ ] Docker containerization
-   [ ] Redis Pub/Sub scaling
-   [ ] Documentation

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

See [LICENSE](./LICENSE) file for details.

## Contact

For questions or feedback, please open an issue on GitHub.

## Run & Test

- Local dev: `uv run uvicorn app.main:app --reload`
- Migrations: `uv run alembic upgrade head`
- Tests: `uv run pytest`

## Docker

- Compose: `docker-compose up --build` (includes Redis)
