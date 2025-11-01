"""
Application DTOs: Chat Data Transfer Objects
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from uuid import UUID


@dataclass
class ChatRequestDTO:
    """DTO for incoming chat requests."""
    user_id: UUID
    session_id: Optional[UUID]
    message: str
    context: Optional[dict] = None


@dataclass
class ChatResponseDTO:
    """DTO for outgoing chat responses."""
    session_id: UUID
    message: str
    citations: List[dict]
    timestamp: datetime
    token_usage: int
    metadata: Optional[dict] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "session_id": str(self.session_id),
            "message": self.message,
            "citations": self.citations,
            "timestamp": self.timestamp.isoformat(),
            "token_usage": self.token_usage,
            "metadata": self.metadata or {},
        }


@dataclass
class SessionDTO:
    """DTO for session information."""
    session_id: UUID
    user_id: UUID
    created_at: datetime
    last_activity_at: datetime
    is_active: bool
    message_count: int
    total_tokens_used: int
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "session_id": str(self.session_id),
            "user_id": str(self.user_id),
            "created_at": self.created_at.isoformat(),
            "last_activity_at": self.last_activity_at.isoformat(),
            "is_active": self.is_active,
            "message_count": self.message_count,
            "total_tokens_used": self.total_tokens_used,
        }


@dataclass
class ProfileDTO:
    """DTO for user profile information."""
    user_id: UUID
    username: str
    email: str
    preferred_sports: List[str]
    preferred_teams: List[str]
    timezone: str
    created_at: datetime
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "user_id": str(self.user_id),
            "username": self.username,
            "email": self.email,
            "preferred_sports": self.preferred_sports,
            "preferred_teams": self.preferred_teams,
            "timezone": self.timezone,
            "created_at": self.created_at.isoformat(),
        }
