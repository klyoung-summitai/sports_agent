"""
Domain Entity: Session
Represents a user's conversation session with context and state.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class Session:
    """
    Session entity managing conversation context and lifecycle.
    Maintains session state and token usage tracking.
    """
    session_id: UUID
    user_id: UUID
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_activity_at: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True
    total_tokens_used: int = 0
    message_count: int = 0
    
    @staticmethod
    def create(user_id: UUID) -> 'Session':
        """Factory method to create a new session."""
        return Session(
            session_id=uuid4(),
            user_id=user_id,
        )
    
    def record_activity(self, tokens_used: int = 0) -> None:
        """Record activity in the session."""
        self.last_activity_at = datetime.utcnow()
        self.total_tokens_used += tokens_used
        self.message_count += 1
    
    def end_session(self) -> None:
        """End the session."""
        self.is_active = False
        self.last_activity_at = datetime.utcnow()
    
    def is_expired(self, timeout_minutes: int = 30) -> bool:
        """Check if session has expired based on inactivity."""
        if not self.is_active:
            return True
        
        elapsed = datetime.utcnow() - self.last_activity_at
        return elapsed.total_seconds() > (timeout_minutes * 60)
    
    def get_duration_minutes(self) -> float:
        """Get session duration in minutes."""
        end_time = self.last_activity_at if not self.is_active else datetime.utcnow()
        duration = end_time - self.created_at
        return duration.total_seconds() / 60
