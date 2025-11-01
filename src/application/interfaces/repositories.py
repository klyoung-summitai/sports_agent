"""
Application Interfaces: Repository Interfaces
Defines contracts for data persistence.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ...domain.entities import Session, UserProfile


class IUserProfileRepository(ABC):
    """Interface for user profile persistence."""
    
    @abstractmethod
    async def save(self, profile: UserProfile) -> None:
        """Save or update a user profile."""
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> Optional[UserProfile]:
        """Retrieve a user profile by ID."""
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[UserProfile]:
        """Retrieve a user profile by email."""
        pass
    
    @abstractmethod
    async def delete(self, user_id: UUID) -> None:
        """Delete a user profile."""
        pass


class ISessionRepository(ABC):
    """Interface for session persistence."""
    
    @abstractmethod
    async def save(self, session: Session) -> None:
        """Save or update a session."""
        pass
    
    @abstractmethod
    async def get_by_id(self, session_id: UUID) -> Optional[Session]:
        """Retrieve a session by ID."""
        pass
    
    @abstractmethod
    async def get_by_user(self, user_id: UUID, active_only: bool = True) -> List[Session]:
        """Retrieve sessions for a user."""
        pass
    
    @abstractmethod
    async def delete(self, session_id: UUID) -> None:
        """Delete a session."""
        pass
