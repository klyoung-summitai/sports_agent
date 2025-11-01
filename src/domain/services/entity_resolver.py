"""
Domain Service: EntityResolver
Resolves sports entities (teams, players, games) from natural language.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..value_objects import Match, WorkflowMemoryEntry


class ICacheService(ABC):
    """Interface for caching service."""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[str]:
        """Get a value from cache."""
        pass
    
    @abstractmethod
    async def set(self, key: str, value: str, ttl_seconds: int = 3600) -> None:
        """Set a value in cache with TTL."""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> None:
        """Delete a value from cache."""
        pass


class ITool(ABC):
    """Interface for sports data tools."""
    
    @abstractmethod
    def capabilities(self) -> dict:
        """Return tool capabilities."""
        pass
    
    @abstractmethod
    async def discover(self, query: str) -> List[Match]:
        """Discover entities matching the query."""
        pass
    
    @abstractmethod
    async def fetch_by_id(self, entity_id: str, fields: Optional[List[str]] = None) -> dict:
        """Fetch entity data by ID."""
        pass


class EntityResolver:
    """
    Domain service for resolving sports entities.
    Implements resolution strategy: Cache → Workflow Memory → Tool Discovery.
    """
    
    def __init__(
        self,
        cache_service: ICacheService,
        tools: List[ITool],
    ):
        """Initialize entity resolver with dependencies."""
        self._cache_service = cache_service
        self._tools = tools
    
    async def resolve_entity(
        self,
        query: str,
        session_id: UUID,
        workflow_memory: List[WorkflowMemoryEntry],
    ) -> Optional[Match]:
        """
        Resolve an entity using the three-tier strategy.
        Returns the best match or None if not found.
        """
        # Step 1: Check cache
        cache_key = self._generate_cache_key(query)
        cached_id = await self._cache_service.get(cache_key)
        
        if cached_id:
            # Try to get full match from tools
            for tool in self._tools:
                try:
                    data = await tool.fetch_by_id(cached_id)
                    if data:
                        return Match(
                            entity_id=cached_id,
                            entity_type=data.get("type", "unknown"),
                            name=data.get("name", query),
                            confidence=1.0,
                            metadata={"source": "cache", "tool": tool.__class__.__name__},
                        )
                except Exception:
                    continue
        
        # Step 2: Check workflow memory
        workflow_match = self._search_workflow_memory(query, workflow_memory)
        if workflow_match:
            # Cache the result
            await self._cache_service.set(cache_key, workflow_match.entity_id)
            return workflow_match
        
        # Step 3: Tool discovery
        best_match = await self._discover_from_tools(query)
        if best_match:
            # Cache the result
            await self._cache_service.set(cache_key, best_match.entity_id)
        
        return best_match
    
    def _generate_cache_key(self, query: str) -> str:
        """Generate a cache key from query."""
        normalized = query.lower().strip()
        return f"entity:{normalized}"
    
    def _search_workflow_memory(
        self,
        query: str,
        workflow_memory: List[WorkflowMemoryEntry],
    ) -> Optional[Match]:
        """Search workflow memory for matching entity."""
        query_lower = query.lower()
        
        for entry in workflow_memory:
            if query_lower in entry.key.lower() or query_lower in entry.value.lower():
                return Match(
                    entity_id=entry.value,
                    entity_type=entry.entity_type,
                    name=entry.key,
                    confidence=0.9,
                    metadata={"source": "workflow_memory", **entry.metadata},
                )
        
        return None
    
    async def _discover_from_tools(self, query: str) -> Optional[Match]:
        """Discover entity from available tools."""
        all_matches: List[Match] = []
        
        for tool in self._tools:
            try:
                matches = await tool.discover(query)
                all_matches.extend(matches)
            except Exception as e:
                # Log error but continue with other tools
                continue
        
        if not all_matches:
            return None
        
        # Return match with highest confidence
        return max(all_matches, key=lambda m: m.confidence)
    
    async def resolve_multiple_entities(
        self,
        queries: List[str],
        session_id: UUID,
        workflow_memory: List[WorkflowMemoryEntry],
    ) -> List[Optional[Match]]:
        """Resolve multiple entities in parallel."""
        results = []
        for query in queries:
            match = await self.resolve_entity(query, session_id, workflow_memory)
            results.append(match)
        return results
