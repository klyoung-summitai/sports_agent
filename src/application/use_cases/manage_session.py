"""
Application Use Case: Manage Session
Handles session lifecycle operations.
"""
from typing import List, Optional
from uuid import UUID

from ...domain.entities import Session
from ..dtos import SessionDTO
from ..interfaces import ISessionRepository


class ManageSessionUseCase:
    """
    Use case for managing user sessions.
    Handles creation, retrieval, and termination of sessions.
    """
    
    def __init__(self, session_repository: ISessionRepository):
        """Initialize use case with session repository."""
        self._session_repository = session_repository
    
    async def create_session(self, user_id: UUID) -> SessionDTO:
        """Create a new session for a user."""
        session = Session.create(user_id)
        await self._session_repository.save(session)
        return self._to_dto(session)
    
    async def get_session(self, session_id: UUID) -> Optional[SessionDTO]:
        """Retrieve a session by ID."""
        session = await self._session_repository.get_by_id(session_id)
        return self._to_dto(session) if session else None
    
    async def get_user_sessions(self, user_id: UUID, active_only: bool = True) -> List[SessionDTO]:
        """Retrieve all sessions for a user."""
        sessions = await self._session_repository.get_by_user(user_id, active_only)
        return [self._to_dto(session) for session in sessions]
    
    async def end_session(self, session_id: UUID) -> bool:
        """End a session."""
        session = await self._session_repository.get_by_id(session_id)
        if not session:
            return False
        
        session.end_session()
        await self._session_repository.save(session)
        return True
    
    def _to_dto(self, session: Session) -> SessionDTO:
        """Convert session entity to DTO."""
        return SessionDTO(
            session_id=session.session_id,
            user_id=session.user_id,
            created_at=session.created_at,
            last_activity_at=session.last_activity_at,
            is_active=session.is_active,
            message_count=session.message_count,
            total_tokens_used=session.total_tokens_used,
        )
