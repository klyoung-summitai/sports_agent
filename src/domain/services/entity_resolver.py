"""
Domain Service: EntityResolver
Resolves sports entities (teams, players, games) from natural language.
"""
import logging
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..value_objects import Match, WorkflowMemoryEntry

logger = logging.getLogger(__name__)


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
        logger.info(f"Resolving entity: '{query}'")
        
        # Step 1: Check cache
        cache_key = self._generate_cache_key(query)
        cached_id = await self._cache_service.get(cache_key)
        
        if cached_id:
            logger.info(f"Found entity in cache: {cached_id}")
            # Try to get full match from tools
            for tool in self._tools:
                tool_name = tool.__class__.__name__
                logger.info(f"[TOOL CALL] {tool_name}.fetch_by_id(entity_id='{cached_id}')")
                try:
                    data = await tool.fetch_by_id(cached_id)
                    logger.info(f"[TOOL RESPONSE] {tool_name}.fetch_by_id() -> {data}")
                    if data:
                        logger.info(f"Successfully fetched entity from {tool_name}")
                        return Match(
                            entity_id=cached_id,
                            entity_type=data.get("type", "unknown"),
                            name=data.get("name", query),
                            confidence=1.0,
                            metadata={"source": "cache", "tool": tool.__class__.__name__},
                        )
                except Exception as e:
                    logger.error(f"[TOOL ERROR] {tool_name}.fetch_by_id() failed: {str(e)}")
                    continue
        
        # Step 2: Check workflow memory
        logger.info("Checking workflow memory...")
        workflow_match = self._search_workflow_memory(query, workflow_memory)
        if workflow_match:
            logger.info(f"Found entity in workflow memory: {workflow_match.entity_id}")
            # Cache the result
            await self._cache_service.set(cache_key, workflow_match.entity_id)
            return workflow_match
        
        # Step 3: Tool discovery
        logger.info("Discovering entity from tools...")
        best_match = await self._discover_from_tools(query)
        if best_match:
            logger.info(f"Found match via tool discovery: {best_match.name} ({best_match.entity_id})")
            # Cache the result
            await self._cache_service.set(cache_key, best_match.entity_id)
        else:
            logger.warning(f"No match found for entity: '{query}'")
        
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
            tool_name = tool.__class__.__name__
            logger.info(f"[TOOL CALL] {tool_name}.discover(query='{query}')")
            try:
                matches = await tool.discover(query)
                logger.info(f"[TOOL RESPONSE] {tool_name}.discover() -> {len(matches)} matches")
                if matches:
                    # Log first match details
                    first_match = matches[0]
                    logger.info(f"[TOOL RESPONSE] Best match: {first_match.name} (confidence: {first_match.confidence}, id: {first_match.entity_id})")
                logger.debug(f"[TOOL RESPONSE] All matches from {tool_name}: {[m.name for m in matches]}")
                all_matches.extend(matches)
            except Exception as e:
                logger.error(f"[TOOL ERROR] {tool_name}.discover() failed: {str(e)}")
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
