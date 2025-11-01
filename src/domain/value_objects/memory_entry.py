"""
Domain Value Objects: Memory Entries
Immutable value objects representing different types of memory.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID


class MemoryType(Enum):
    """Types of memory in the system."""
    CONVERSATIONAL = "conversational"
    WORKFLOW = "workflow"
    EPISODIC = "episodic"


@dataclass(frozen=True)
class ConversationalMemoryEntry:
    """
    Immutable value object for conversational memory.
    Stores full message transcript.
    """
    session_id: UUID
    message_id: UUID
    role: str
    content: str
    timestamp: datetime
    token_count: int
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "session_id": str(self.session_id),
            "message_id": str(self.message_id),
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "token_count": self.token_count,
        }


@dataclass(frozen=True)
class WorkflowMemoryEntry:
    """
    Immutable value object for workflow memory.
    Stores operational artifacts like entity mappings.
    """
    session_id: UUID
    key: str
    value: str
    entity_type: str  # e.g., "team", "player", "game"
    timestamp: datetime
    metadata: dict
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "session_id": str(self.session_id),
            "key": self.key,
            "value": self.value,
            "entity_type": self.entity_type,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }


@dataclass(frozen=True)
class EpisodicMemoryEntry:
    """
    Immutable value object for episodic memory.
    Stores condensed summaries of conversations.
    """
    session_id: UUID
    user_id: UUID
    summary: str
    start_time: datetime
    end_time: datetime
    message_count: int
    key_entities: list[str]
    
    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "session_id": str(self.session_id),
            "user_id": str(self.user_id),
            "summary": self.summary,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "message_count": self.message_count,
            "key_entities": self.key_entities,
        }
