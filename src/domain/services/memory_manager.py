"""
Domain Service: MemoryManager
Orchestrates memory operations across different memory types.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..entities import Message, Session
from ..value_objects import (
    ConversationalMemoryEntry,
    EpisodicMemoryEntry,
    WorkflowMemoryEntry,
)


class IConversationalMemoryRepository(ABC):
    """Interface for conversational memory persistence."""
    
    @abstractmethod
    async def save(self, entry: ConversationalMemoryEntry) -> None:
        """Save a conversational memory entry."""
        pass
    
    @abstractmethod
    async def get_by_session(self, session_id: UUID, limit: Optional[int] = None) -> List[ConversationalMemoryEntry]:
        """Retrieve conversational memory for a session."""
        pass
    
    @abstractmethod
    async def delete_by_session(self, session_id: UUID) -> None:
        """Delete conversational memory for a session."""
        pass


class IWorkflowMemoryRepository(ABC):
    """Interface for workflow memory persistence."""
    
    @abstractmethod
    async def save(self, entry: WorkflowMemoryEntry) -> None:
        """Save a workflow memory entry."""
        pass
    
    @abstractmethod
    async def get_by_session(self, session_id: UUID) -> List[WorkflowMemoryEntry]:
        """Retrieve workflow memory for a session."""
        pass
    
    @abstractmethod
    async def get_by_key(self, session_id: UUID, key: str) -> Optional[WorkflowMemoryEntry]:
        """Retrieve a specific workflow memory entry."""
        pass
    
    @abstractmethod
    async def delete_by_session(self, session_id: UUID) -> None:
        """Delete workflow memory for a session."""
        pass


class IEpisodicMemoryRepository(ABC):
    """Interface for episodic memory persistence."""
    
    @abstractmethod
    async def save(self, entry: EpisodicMemoryEntry) -> None:
        """Save an episodic memory entry."""
        pass
    
    @abstractmethod
    async def get_by_user(self, user_id: UUID, limit: Optional[int] = None) -> List[EpisodicMemoryEntry]:
        """Retrieve episodic memories for a user."""
        pass
    
    @abstractmethod
    async def get_by_session(self, session_id: UUID) -> Optional[EpisodicMemoryEntry]:
        """Retrieve episodic memory for a specific session."""
        pass


class MemoryManager:
    """
    Domain service managing memory operations.
    Orchestrates conversational, workflow, and episodic memory.
    """
    
    def __init__(
        self,
        conversational_repo: IConversationalMemoryRepository,
        workflow_repo: IWorkflowMemoryRepository,
        episodic_repo: IEpisodicMemoryRepository,
        max_context_tokens: int = 8000,
    ):
        """Initialize memory manager with repository dependencies."""
        self._conversational_repo = conversational_repo
        self._workflow_repo = workflow_repo
        self._episodic_repo = episodic_repo
        self._max_context_tokens = max_context_tokens
    
    async def store_message(self, message: Message) -> None:
        """Store a message in conversational memory."""
        entry = ConversationalMemoryEntry(
            session_id=message.session_id,
            message_id=message.message_id,
            role=message.role.value,
            content=message.content,
            timestamp=message.timestamp,
            token_count=message.estimate_tokens(),
        )
        await self._conversational_repo.save(entry)
    
    async def store_workflow_artifact(self, entry: WorkflowMemoryEntry) -> None:
        """Store a workflow memory artifact."""
        await self._workflow_repo.save(entry)
    
    async def retrieve_workflow_artifact(self, session_id: UUID, key: str) -> Optional[WorkflowMemoryEntry]:
        """Retrieve a specific workflow artifact."""
        return await self._workflow_repo.get_by_key(session_id, key)
    
    async def get_conversational_context(self, session_id: UUID) -> List[ConversationalMemoryEntry]:
        """Retrieve conversational context for a session."""
        return await self._conversational_repo.get_by_session(session_id)
    
    async def get_workflow_context(self, session_id: UUID) -> List[WorkflowMemoryEntry]:
        """Retrieve workflow context for a session."""
        return await self._workflow_repo.get_by_session(session_id)
    
    async def calculate_context_tokens(self, session_id: UUID) -> int:
        """Calculate total tokens in current context."""
        conversational = await self._conversational_repo.get_by_session(session_id)
        return sum(entry.token_count for entry in conversational)
    
    async def should_summarize(self, session_id: UUID) -> bool:
        """Determine if context should be summarized."""
        tokens = await self.calculate_context_tokens(session_id)
        return tokens > (self._max_context_tokens * 0.8)  # 80% threshold
    
    async def create_episodic_summary(self, entry: EpisodicMemoryEntry) -> None:
        """Create an episodic summary from conversational memory."""
        await self._episodic_repo.save(entry)
    
    async def get_user_episodic_memories(self, user_id: UUID, limit: int = 10) -> List[EpisodicMemoryEntry]:
        """Retrieve recent episodic memories for a user."""
        return await self._episodic_repo.get_by_user(user_id, limit)
