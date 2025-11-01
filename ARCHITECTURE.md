# Architecture Documentation

## Overview

The Sports Stats Agent is built using a strict **Layered Domain-Driven Design (DDD)** architecture with **Object-Oriented Programming (OOP)** principles. Every component follows SOLID principles and dependency injection patterns.

## Layer Responsibilities

### 1. Domain Layer (`src/domain/`)

**Purpose**: Contains pure business logic and domain models. No dependencies on infrastructure or frameworks.

#### Entities
Domain objects with identity and lifecycle:
- `UserProfile`: User identity and preferences
- `Session`: Conversation session with state
- `Message`: Individual message in conversation

**Key Characteristics**:
- Encapsulate business rules
- Own their behavior
- Immutable where appropriate
- No infrastructure dependencies

#### Value Objects
Immutable objects defined by their attributes:
- `ConversationalMemoryEntry`: Message record
- `WorkflowMemoryEntry`: Entity mapping
- `EpisodicMemoryEntry`: Conversation summary
- `Match`: Entity discovery result
- `ToolResponse`: Tool data response
- `Citation`: Data source citation

**Key Characteristics**:
- Immutable (frozen dataclasses)
- Equality by value
- No identity
- Self-validating

#### Domain Services
Operations spanning multiple entities or requiring external dependencies:
- `MemoryManager`: Orchestrates memory operations
- `EntityResolver`: Resolves entities using cache and tools

**Key Characteristics**:
- Stateless
- Depend on interfaces, not implementations
- Coordinate domain objects
- Enforce business rules

### 2. Application Layer (`src/application/`)

**Purpose**: Orchestrates use cases and coordinates domain objects. Thin layer that delegates to domain.

#### Use Cases
Implement specific application workflows:
- `ProcessChatMessageUseCase`: Handle chat interaction
- `ManageSessionUseCase`: Session lifecycle
- `ManageProfileUseCase`: Profile management

**Key Characteristics**:
- Single responsibility per use case
- Orchestrate domain services
- Transaction boundaries
- No business logic (delegates to domain)

#### DTOs (Data Transfer Objects)
Transfer data between layers:
- `ChatRequestDTO`, `ChatResponseDTO`
- `SessionDTO`, `ProfileDTO`

**Key Characteristics**:
- Simple data containers
- Validation at boundaries
- Serialization support

#### Interfaces
Define contracts for infrastructure:
- `IUserProfileRepository`
- `ISessionRepository`
- `ILLMProvider`
- `IConversationalMemoryRepository`
- `IWorkflowMemoryRepository`
- `IEpisodicMemoryRepository`

**Key Characteristics**:
- Abstract base classes
- No implementation details
- Dependency inversion

### 3. Infrastructure Layer (`src/infrastructure/`)

**Purpose**: Implements interfaces with concrete technologies. All external dependencies live here.

#### Persistence (`infrastructure/persistence/`)
PostgreSQL implementations:
- `PostgresUserProfileRepository`
- `PostgresSessionRepository`
- `PostgresConversationalMemoryRepository`
- `PostgresWorkflowMemoryRepository`
- `PostgresEpisodicMemoryRepository`

**Key Characteristics**:
- Implement repository interfaces
- Handle database connections
- Map between domain and persistence models

#### Caching (`infrastructure/caching/`)
Redis implementation:
- `RedisCacheService`: Implements `ICacheService`

**Key Characteristics**:
- Fast in-memory caching
- TTL support
- Graceful degradation

#### Tools (`infrastructure/tools/`)
External sports data sources:
- `BaseSportsTool`: Abstract base
- `ESPNTool`: ESPN API integration
- `MockSportsTool`: Testing tool

**Key Characteristics**:
- Implement `ITool` interface
- Handle API calls
- Error handling and fallbacks

#### LLM Providers (`infrastructure/llm/`)
Language model integrations:
- `OpenAIProvider`: OpenAI API
- `LocalLLMProvider`: Ollama/local models

**Key Characteristics**:
- Implement `ILLMProvider` interface
- Token counting
- Prompt formatting

#### Security (`infrastructure/security/`)
Authentication and protection:
- `JWTHandler`: JWT token management
- `RateLimiter`: Request rate limiting

#### Observability (`infrastructure/observability/`)
Monitoring and logging:
- `StructuredLogger`: PII-safe logging
- `MetricsCollector`: Performance metrics

### 4. Presentation Layer (`src/presentation/`)

**Purpose**: HTTP API and dependency injection. Thin layer that delegates to application layer.

#### API Routes (`presentation/api/routes/`)
FastAPI endpoints:
- `chat.py`: Chat endpoints
- `session.py`: Session management
- `profile.py`: Profile management
- `tools.py`: Tool information
- `status.py`: Health checks

**Key Characteristics**:
- Request validation
- Response formatting
- Error handling
- Minimal logic

#### Models (`presentation/api/models.py`)
Pydantic request/response models:
- Input validation
- OpenAPI documentation
- Serialization

#### Dependencies (`presentation/api/dependencies.py`)
Dependency injection:
- Factory functions
- Scoped dependencies
- Authentication

#### Container (`presentation/container.py`)
Dependency injection container:
- Lifecycle management
- Dependency wiring
- Configuration

## Design Patterns

### Dependency Injection
All dependencies injected via constructor:
```python
class ProcessChatMessageUseCase:
    def __init__(
        self,
        session_repository: ISessionRepository,
        memory_manager: MemoryManager,
        entity_resolver: EntityResolver,
        llm_provider: ILLMProvider,
    ):
        self._session_repository = session_repository
        self._memory_manager = memory_manager
        self._entity_resolver = entity_resolver
        self._llm_provider = llm_provider
```

### Repository Pattern
Abstract data access:
```python
class IUserProfileRepository(ABC):
    @abstractmethod
    async def save(self, profile: UserProfile) -> None:
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> Optional[UserProfile]:
        pass
```

### Factory Pattern
Object creation:
```python
@staticmethod
def create(user_id: UUID) -> 'Session':
    return Session(
        session_id=uuid4(),
        user_id=user_id,
    )
```

### Strategy Pattern
Pluggable algorithms (LLM providers, tools):
```python
class ITool(ABC):
    @abstractmethod
    async def discover(self, query: str) -> List[Match]:
        pass
```

## Data Flow

### Chat Message Processing

```
1. User Request → FastAPI Endpoint
   ↓
2. Request Validation → Pydantic Model
   ↓
3. Use Case Execution → ProcessChatMessageUseCase
   ↓
4. Session Management → SessionRepository
   ↓
5. Memory Retrieval → MemoryManager
   ↓
6. Entity Resolution → EntityResolver
   ├─ Cache Check → RedisCacheService
   ├─ Workflow Memory → WorkflowMemoryRepository
   └─ Tool Discovery → ESPNTool/MockTool
   ↓
7. LLM Interaction → OpenAIProvider/LocalLLMProvider
   ↓
8. Response Storage → MemoryManager
   ↓
9. Response Formatting → ChatResponseDTO
   ↓
10. HTTP Response → FastAPI
```

## Memory Architecture

### Three-Tier System

#### Conversational Memory
- **Purpose**: Full message transcript
- **Storage**: PostgreSQL
- **Lifecycle**: Per session
- **Summarization**: When approaching token limit

#### Workflow Memory
- **Purpose**: Entity mappings (team name → ID)
- **Storage**: PostgreSQL + Redis cache
- **Lifecycle**: Per session
- **Persistence**: Maintained during summarization

#### Episodic Memory
- **Purpose**: Condensed conversation summaries
- **Storage**: PostgreSQL
- **Lifecycle**: Per user, across sessions
- **Usage**: Long-term context

### Context Management

```python
async def should_summarize(self, session_id: UUID) -> bool:
    tokens = await self.calculate_context_tokens(session_id)
    return tokens > (self._max_context_tokens * 0.8)  # 80% threshold
```

## Entity Resolution

### Three-Stage Strategy

1. **Redis Cache**: Fast lookup for recent entities
2. **Workflow Memory**: Session-specific mappings
3. **Tool Discovery**: External API search

```python
async def resolve_entity(
    self,
    query: str,
    session_id: UUID,
    workflow_memory: List[WorkflowMemoryEntry],
) -> Optional[Match]:
    # Stage 1: Cache
    cached_id = await self._cache_service.get(cache_key)
    if cached_id:
        return self._fetch_from_cache(cached_id)
    
    # Stage 2: Workflow Memory
    match = self._search_workflow_memory(query, workflow_memory)
    if match:
        return match
    
    # Stage 3: Tool Discovery
    return await self._discover_from_tools(query)
```

## SOLID Principles Application

### Single Responsibility
Each class has one reason to change:
- `MemoryManager`: Memory operations only
- `EntityResolver`: Entity resolution only
- `ProcessChatMessageUseCase`: Chat workflow only

### Open/Closed
Open for extension, closed for modification:
- New tools extend `BaseSportsTool`
- New LLM providers implement `ILLMProvider`
- No modification of existing code

### Liskov Substitution
Subtypes are substitutable:
- Any `ITool` can replace another
- Any `ILLMProvider` can replace another
- Behavior contracts maintained

### Interface Segregation
Clients depend only on what they use:
- Separate interfaces for each repository
- Specific tool capabilities
- Focused service interfaces

### Dependency Inversion
Depend on abstractions:
- Use cases depend on `IRepository`, not `PostgresRepository`
- Domain services depend on `ITool`, not `ESPNTool`
- All dependencies injected

## Testing Strategy

### Unit Tests
- Domain entities and value objects
- Domain services with mocked dependencies
- Use cases with mocked repositories

### Integration Tests
- Repository implementations with test database
- API endpoints with test client
- End-to-end workflows

### Test Doubles
- Mock implementations for external services
- In-memory repositories for testing
- Fake LLM providers

## Performance Considerations

### Caching Strategy
- Entity ID mappings in Redis
- TTL-based expiration
- Cache warming for popular entities

### Database Optimization
- Indexes on foreign keys
- Composite indexes for queries
- Connection pooling

### Async Operations
- All I/O operations async
- Parallel tool queries
- Non-blocking LLM calls

## Security Architecture

### Authentication
- JWT tokens
- User isolation
- Session validation

### Authorization
- Per-user data access
- Session ownership verification
- Rate limiting per user

### Data Protection
- PII redaction in logs
- Encrypted connections
- Secure credential storage

## Observability

### Logging
- Structured JSON logs
- Context propagation
- PII redaction

### Metrics
- Request counts
- Response times
- Token usage
- Cache hit rates

### Health Checks
- Database connectivity
- Cache availability
- LLM provider status

## Extensibility Points

### Adding New Sports Data Source
1. Extend `BaseSportsTool`
2. Implement required methods
3. Register in container

### Adding New LLM Provider
1. Implement `ILLMProvider`
2. Handle provider-specific logic
3. Configure in settings

### Adding New Memory Type
1. Define value object
2. Create repository interface
3. Implement persistence
4. Update `MemoryManager`

### Adding New Use Case
1. Create use case class
2. Define dependencies
3. Implement business logic
4. Add API endpoint

## Deployment Architecture

### Container Strategy
- Multi-stage Docker builds
- Separate containers per service
- Docker Compose orchestration

### Service Dependencies
- PostgreSQL: Persistence
- Redis: Caching
- Ollama: Local LLM (optional)
- API: Application server

### Scaling Considerations
- Stateless API servers
- Shared database and cache
- Horizontal scaling ready
- Load balancer compatible
