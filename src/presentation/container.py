"""
Presentation Layer: Dependency Injection Container
Manages application dependencies and lifecycle.
"""
from typing import List

import asyncpg
import redis.asyncio as redis

from ..application.interfaces import ILLMProvider, ISessionRepository, IUserProfileRepository
from ..domain.services import (
    EntityResolver,
    ICacheService,
    IConversationalMemoryRepository,
    IEpisodicMemoryRepository,
    ITool,
    IWorkflowMemoryRepository,
    MemoryManager,
)
from ..infrastructure.caching import RedisCacheService
from ..infrastructure.llm import LocalLLMProvider, OpenAIProvider
from ..infrastructure.persistence import (
    PostgresConversationalMemoryRepository,
    PostgresEpisodicMemoryRepository,
    PostgresSessionRepository,
    PostgresUserProfileRepository,
    PostgresWorkflowMemoryRepository,
)
from ..infrastructure.tools import ESPNTool, MockSportsTool, TheSportsDBTool


class Container:
    """
    Dependency injection container.
    Manages creation and lifecycle of all application dependencies.
    """
    
    def __init__(self):
        """Initialize container with None values."""
        self._db_pool: asyncpg.Pool = None
        self._redis_client: redis.Redis = None
        
        # Repositories
        self._user_profile_repository: IUserProfileRepository = None
        self._session_repository: ISessionRepository = None
        self._conversational_memory_repository: IConversationalMemoryRepository = None
        self._workflow_memory_repository: IWorkflowMemoryRepository = None
        self._episodic_memory_repository: IEpisodicMemoryRepository = None
        
        # Services
        self._cache_service: ICacheService = None
        self._memory_manager: MemoryManager = None
        self._entity_resolver: EntityResolver = None
        self._llm_provider: ILLMProvider = None
        
        # Tools
        self._tools: List[ITool] = []
    
    async def initialize(
        self,
        db_url: str,
        redis_url: str,
        llm_provider_type: str = "local",
        llm_config: dict = None,
    ) -> None:
        """
        Initialize all dependencies.
        
        Args:
            db_url: PostgreSQL connection URL
            redis_url: Redis connection URL
            llm_provider_type: Type of LLM provider ("openai" or "local")
            llm_config: Configuration for LLM provider
        """
        # Initialize database pool
        self._db_pool = await asyncpg.create_pool(
            db_url,
            min_size=5,
            max_size=20,
        )
        
        # Initialize Redis client
        self._redis_client = redis.from_url(redis_url)
        
        # Initialize repositories
        self._user_profile_repository = PostgresUserProfileRepository(self._db_pool)
        self._session_repository = PostgresSessionRepository(self._db_pool)
        self._conversational_memory_repository = PostgresConversationalMemoryRepository(self._db_pool)
        self._workflow_memory_repository = PostgresWorkflowMemoryRepository(self._db_pool)
        self._episodic_memory_repository = PostgresEpisodicMemoryRepository(self._db_pool)
        
        # Initialize cache service
        self._cache_service = RedisCacheService(self._redis_client)
        
        # Initialize tools
        self._tools = [
            # MockSportsTool(),  # Disabled for now
            # ESPNTool(),  # Disabled for now
            TheSportsDBTool(),  # TheSportsDB API tool (comprehensive sports data)
        ]
        
        # Initialize LLM provider
        llm_config = llm_config or {}
        if llm_provider_type == "openai":
            self._llm_provider = OpenAIProvider(
                api_key=llm_config.get("api_key"),
                model=llm_config.get("model", "gpt-4"),
                organization=llm_config.get("organization"),
            )
        else:
            self._llm_provider = LocalLLMProvider(
                base_url=llm_config.get("base_url", "http://localhost:11434"),
                model=llm_config.get("model", "llama2"),
            )
        
        # Initialize domain services
        self._memory_manager = MemoryManager(
            conversational_repo=self._conversational_memory_repository,
            workflow_repo=self._workflow_memory_repository,
            episodic_repo=self._episodic_memory_repository,
            max_context_tokens=llm_config.get("max_context_tokens", 8000),
        )
        
        self._entity_resolver = EntityResolver(
            cache_service=self._cache_service,
            tools=self._tools,
        )
    
    async def shutdown(self) -> None:
        """Shutdown and cleanup resources."""
        if self._db_pool:
            await self._db_pool.close()
        
        if self._redis_client:
            await self._redis_client.close()
    
    # Property accessors
    @property
    def user_profile_repository(self) -> IUserProfileRepository:
        """Get user profile repository."""
        return self._user_profile_repository
    
    @property
    def session_repository(self) -> ISessionRepository:
        """Get session repository."""
        return self._session_repository
    
    @property
    def conversational_memory_repository(self) -> IConversationalMemoryRepository:
        """Get conversational memory repository."""
        return self._conversational_memory_repository
    
    @property
    def workflow_memory_repository(self) -> IWorkflowMemoryRepository:
        """Get workflow memory repository."""
        return self._workflow_memory_repository
    
    @property
    def episodic_memory_repository(self) -> IEpisodicMemoryRepository:
        """Get episodic memory repository."""
        return self._episodic_memory_repository
    
    @property
    def cache_service(self) -> ICacheService:
        """Get cache service."""
        return self._cache_service
    
    @property
    def memory_manager(self) -> MemoryManager:
        """Get memory manager."""
        return self._memory_manager
    
    @property
    def entity_resolver(self) -> EntityResolver:
        """Get entity resolver."""
        return self._entity_resolver
    
    @property
    def llm_provider(self) -> ILLMProvider:
        """Get LLM provider."""
        return self._llm_provider
    
    @property
    def tools(self) -> List[ITool]:
        """Get available tools."""
        return self._tools
