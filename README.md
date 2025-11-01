# Sports Stats Agent

A conversational sports statistics system built with strict Object-Oriented Programming (OOP) and Domain-Driven Design (DDD) principles. Provides natural language interface for querying sports data across multiple sports and leagues.

## Architecture

### Layered DDD Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Presentation Layer                      │
│  (FastAPI Endpoints, Request/Response Models)            │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                  Application Layer                       │
│  (Use Cases, DTOs, Interfaces)                          │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                    Domain Layer                          │
│  (Entities, Value Objects, Domain Services)             │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                Infrastructure Layer                      │
│  (Repositories, External APIs, Caching, LLM)            │
└─────────────────────────────────────────────────────────┘
```

### Key Components

#### Domain Layer
- **Entities**: `UserProfile`, `Session`, `Message`
- **Value Objects**: `ConversationalMemoryEntry`, `WorkflowMemoryEntry`, `EpisodicMemoryEntry`, `Match`, `ToolResponse`, `Citation`
- **Domain Services**: `MemoryManager`, `EntityResolver`

#### Application Layer
- **Use Cases**: `ProcessChatMessageUseCase`, `ManageSessionUseCase`, `ManageProfileUseCase`
- **DTOs**: Data transfer objects for API communication
- **Interfaces**: Repository and service contracts

#### Infrastructure Layer
- **Repositories**: PostgreSQL implementations for all persistence
- **Caching**: Redis-based caching service
- **Tools**: ESPN API, Mock tools for sports data
- **LLM Providers**: OpenAI and Local LLM (Ollama) implementations
- **Security**: JWT authentication, rate limiting
- **Observability**: Structured logging, metrics collection

#### Presentation Layer
- **API Endpoints**: `/chat`, `/session`, `/profile`, `/tools`, `/status`
- **Dependency Injection**: Container-based DI pattern

## Features

### Core Functionality
- ✅ Natural language sports queries
- ✅ Multi-sport support (NFL, NBA, MLB, NHL, MLS)
- ✅ Entity resolution (teams, players, games)
- ✅ Conversational memory with context tracking
- ✅ Workflow memory for entity mappings
- ✅ Episodic memory with automatic summarization
- ✅ Per-user profiles and preferences
- ✅ Session management

### Technical Features
- ✅ Strict OOP + DDD architecture
- ✅ Dependency injection throughout
- ✅ PostgreSQL for persistence
- ✅ Redis for caching
- ✅ Pluggable LLM providers (OpenAI, Local)
- ✅ JWT authentication
- ✅ Rate limiting
- ✅ Structured logging with PII redaction
- ✅ Metrics collection
- ✅ Health checks
- ✅ Docker containerization

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Local Development

1. **Clone the repository**
```bash
git clone <repository-url>
cd sport_agent
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Start dependencies**
```bash
# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Initialize database
psql -U postgres -h localhost -f database/schema.sql sports_agent
```

6. **Run application**
```bash
uvicorn src.main:app --reload
```

### Docker Deployment

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

## API Documentation

### Endpoints

#### Chat
- `POST /chat` - Send a message and receive AI response

#### Session
- `POST /session` - Create a new session
- `GET /session/{session_id}` - Get session details
- `GET /session/user/{user_id}` - Get user's sessions
- `DELETE /session/{session_id}` - End a session

#### Profile
- `POST /profile` - Create user profile
- `GET /profile/{user_id}` - Get user profile
- `PUT /profile/{user_id}` - Update user preferences

#### Tools
- `GET /tools` - Get available sports data tools

#### Status
- `GET /status/health` - Health check

### Example Usage

**Create a profile:**
```bash
curl -X POST http://localhost:8000/profile \
  -H "Content-Type: application/json" \
  -d '{
    "username": "sports_fan",
    "email": "fan@example.com",
    "preferred_sports": ["basketball", "football"]
  }'
```

**Start a chat:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "your-user-id",
    "message": "What was the Lakers score last night?"
  }'
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/sports_agent` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `LLM_PROVIDER` | LLM provider type | `local` |
| `LLM_MODEL` | Model name | `llama2` |
| `LOCAL_LLM_URL` | Local LLM endpoint | `http://localhost:11434` |
| `OPENAI_API_KEY` | OpenAI API key | - |
| `MAX_CONTEXT_TOKENS` | Max context window | `8000` |
| `JWT_SECRET` | JWT signing secret | - |
| `RATE_LIMIT_PER_MINUTE` | Rate limit | `60` |
| `LOG_LEVEL` | Logging level | `INFO` |

## Architecture Principles

### SOLID Principles
- **Single Responsibility**: Each class has one reason to change
- **Open/Closed**: Open for extension, closed for modification
- **Liskov Substitution**: Subtypes must be substitutable
- **Interface Segregation**: Clients shouldn't depend on unused interfaces
- **Dependency Inversion**: Depend on abstractions, not concretions

### DDD Patterns
- **Entities**: Objects with identity and lifecycle
- **Value Objects**: Immutable objects defined by attributes
- **Aggregates**: Cluster of entities treated as a unit
- **Repositories**: Abstraction for data persistence
- **Domain Services**: Operations that don't belong to entities
- **Application Services**: Orchestrate use cases

### Memory Architecture

#### Three-Tier Memory System
1. **Conversational Memory**: Full message transcript
2. **Workflow Memory**: Entity mappings and operational artifacts
3. **Episodic Memory**: Condensed summaries of past conversations

#### Context Management
- Token tracking and limits
- Automatic summarization when approaching limits
- Workflow memory preserved during summarization

#### Entity Resolution Strategy
1. Check Redis cache
2. Check workflow memory
3. Discover via external tools

## Development

### Running Tests
```bash
pytest tests/ -v --cov=src
```

### Code Quality
```bash
# Format code
black src/

# Lint
flake8 src/

# Type checking
mypy src/
```

### Project Structure
```
sport_agent/
├── src/
│   ├── domain/              # Domain layer
│   │   ├── entities/        # Domain entities
│   │   ├── value_objects/   # Value objects
│   │   └── services/        # Domain services
│   ├── application/         # Application layer
│   │   ├── use_cases/       # Use case implementations
│   │   ├── dtos/            # Data transfer objects
│   │   └── interfaces/      # Service interfaces
│   ├── infrastructure/      # Infrastructure layer
│   │   ├── persistence/     # Database repositories
│   │   ├── caching/         # Cache implementations
│   │   ├── tools/           # External API tools
│   │   ├── llm/             # LLM providers
│   │   ├── security/        # Auth & rate limiting
│   │   └── observability/   # Logging & metrics
│   ├── presentation/        # Presentation layer
│   │   └── api/             # FastAPI routes
│   ├── config.py            # Configuration
│   └── main.py              # Application entry point
├── database/
│   └── schema.sql           # Database schema
├── docker-compose.yml       # Docker services
├── Dockerfile               # Application container
└── requirements.txt         # Python dependencies
```

## Extending the System

### Adding a New Sports Tool

1. Create tool class inheriting from `BaseSportsTool`:
```python
from infrastructure.tools import BaseSportsTool

class NewSportsTool(BaseSportsTool):
    def __init__(self, api_key: str):
        super().__init__("NewTool", api_key)
    
    def capabilities(self) -> dict:
        # Return tool capabilities
        pass
    
    async def discover(self, query: str) -> List[Match]:
        # Implement entity discovery
        pass
    
    async def fetch_by_id(self, entity_id: str, fields: Optional[List[str]]) -> dict:
        # Implement data fetching
        pass
```

2. Register in container (`presentation/container.py`):
```python
self._tools.append(NewSportsTool(api_key="..."))
```

### Adding a New LLM Provider

1. Implement `ILLMProvider` interface
2. Register in container initialization
3. Configure via environment variables

## Security

- JWT-based authentication
- Rate limiting per user/IP
- PII redaction in logs
- SQL injection prevention via parameterized queries
- CORS configuration
- Environment-based secrets

## Monitoring

### Health Checks
- Database connectivity
- Redis availability
- LLM provider status

### Metrics
- Request counts
- Response times
- Token usage
- Cache hit rates
- Error rates

### Logging
- Structured JSON logs
- PII redaction
- Context tracking (user_id, session_id)
- Error tracking with stack traces

## License

MIT License - See LICENSE file for details

## Contributing

1. Follow OOP + DDD principles strictly
2. Ensure all dependencies are injected
3. Write tests for new features
4. Update documentation
5. Follow code style (Black, Flake8)
