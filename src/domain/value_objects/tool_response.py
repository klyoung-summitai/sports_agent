"""
Domain Value Objects: Tool Responses
Immutable value objects for tool interactions.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional


@dataclass(frozen=True)
class Match:
    """
    Immutable value object representing a discovered entity match.
    """
    entity_id: str
    entity_type: str
    name: str
    confidence: float
    metadata: dict
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "entity_id": self.entity_id,
            "entity_type": self.entity_type,
            "name": self.name,
            "confidence": self.confidence,
            "metadata": self.metadata,
        }


@dataclass(frozen=True)
class ToolResponse:
    """
    Immutable value object representing a tool's response.
    """
    tool_name: str
    entity_id: str
    data: dict
    timestamp: datetime
    source: str
    cached: bool = False
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "tool_name": self.tool_name,
            "entity_id": self.entity_id,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
            "cached": self.cached,
        }
    
    def get_field(self, field_name: str) -> Optional[Any]:
        """Get a specific field from the data."""
        return self.data.get(field_name)


@dataclass(frozen=True)
class Citation:
    """
    Immutable value object representing a data citation.
    """
    source: str
    entity_id: str
    entity_name: str
    timestamp: datetime
    
    def to_string(self) -> str:
        """Convert to human-readable citation string."""
        return f"[Source: {self.source}, Entity: {self.entity_name} ({self.entity_id}), Retrieved: {self.timestamp.isoformat()}]"
