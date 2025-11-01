"""
Domain Entity: Message
Represents a single message in a conversation.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class MessageRole(Enum):
    """Enumeration of message roles in a conversation."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


@dataclass
class Message:
    """
    Message entity representing a single conversational turn.
    Encapsulates message content, metadata, and token usage.
    """
    message_id: UUID
    session_id: UUID
    role: MessageRole
    content: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    token_count: int = 0
    metadata: dict = field(default_factory=dict)
    
    @staticmethod
    def create_user_message(session_id: UUID, content: str) -> 'Message':
        """Factory method to create a user message."""
        return Message(
            message_id=uuid4(),
            session_id=session_id,
            role=MessageRole.USER,
            content=content,
        )
    
    @staticmethod
    def create_assistant_message(session_id: UUID, content: str, token_count: int = 0) -> 'Message':
        """Factory method to create an assistant message."""
        return Message(
            message_id=uuid4(),
            session_id=session_id,
            role=MessageRole.ASSISTANT,
            content=content,
            token_count=token_count,
        )
    
    @staticmethod
    def create_system_message(session_id: UUID, content: str) -> 'Message':
        """Factory method to create a system message."""
        return Message(
            message_id=uuid4(),
            session_id=session_id,
            role=MessageRole.SYSTEM,
            content=content,
        )
    
    def add_metadata(self, key: str, value: any) -> None:
        """Add metadata to the message."""
        self.metadata[key] = value
    
    def estimate_tokens(self) -> int:
        """Estimate token count based on content length (rough approximation)."""
        if self.token_count > 0:
            return self.token_count
        # Rough estimate: ~4 characters per token
        return len(self.content) // 4
