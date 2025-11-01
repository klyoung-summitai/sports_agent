"""
Infrastructure: Base Tool Implementation
Abstract base for sports data tools with common functionality.
"""
from abc import abstractmethod
from typing import List, Optional

from ...domain.services import ITool
from ...domain.value_objects import Match


class BaseSportsTool(ITool):
    """
    Abstract base class for sports data tools.
    Provides common functionality and enforces interface contract.
    """
    
    def __init__(self, tool_name: str, api_key: Optional[str] = None):
        """Initialize tool with name and optional API key."""
        self._tool_name = tool_name
        self._api_key = api_key
    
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
    
    def get_tool_name(self) -> str:
        """Get the tool name."""
        return self._tool_name
    
    def _create_match(
        self,
        entity_id: str,
        entity_type: str,
        name: str,
        confidence: float,
        **metadata
    ) -> Match:
        """Helper to create a Match object."""
        return Match(
            entity_id=entity_id,
            entity_type=entity_type,
            name=name,
            confidence=confidence,
            metadata={
                "tool": self._tool_name,
                **metadata,
            },
        )
    
    def _normalize_query(self, query: str) -> str:
        """Normalize query string for matching."""
        return query.lower().strip()
    
    def _calculate_confidence(self, query: str, result_name: str) -> float:
        """Calculate confidence score for a match."""
        query_norm = self._normalize_query(query)
        result_norm = self._normalize_query(result_name)
        
        # Exact match
        if query_norm == result_norm:
            return 1.0
        
        # Contains match
        if query_norm in result_norm or result_norm in query_norm:
            return 0.8
        
        # Partial word match
        query_words = set(query_norm.split())
        result_words = set(result_norm.split())
        overlap = len(query_words & result_words)
        
        if overlap > 0:
            return 0.5 + (overlap / max(len(query_words), len(result_words))) * 0.3
        
        return 0.3
