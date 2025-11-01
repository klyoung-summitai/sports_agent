"""
Infrastructure: PostgreSQL Repository Implementations
Concrete implementations of repository interfaces using PostgreSQL.
"""
from typing import List, Optional
from uuid import UUID

import asyncpg

from ...application.interfaces import ISessionRepository, IUserProfileRepository
from ...domain.entities import Session, UserProfile
from ...domain.services import (
    IConversationalMemoryRepository,
    IEpisodicMemoryRepository,
    IWorkflowMemoryRepository,
)
from ...domain.value_objects import (
    ConversationalMemoryEntry,
    EpisodicMemoryEntry,
    WorkflowMemoryEntry,
)


class PostgresUserProfileRepository(IUserProfileRepository):
    """PostgreSQL implementation of user profile repository."""
    
    def __init__(self, connection_pool: asyncpg.Pool):
        """Initialize with database connection pool."""
        self._pool = connection_pool
    
    async def save(self, profile: UserProfile) -> None:
        """Save or update a user profile."""
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO user_profiles (
                    user_id, username, email, preferred_sports, preferred_teams,
                    timezone, created_at, updated_at, is_active
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                ON CONFLICT (user_id) DO UPDATE SET
                    username = EXCLUDED.username,
                    email = EXCLUDED.email,
                    preferred_sports = EXCLUDED.preferred_sports,
                    preferred_teams = EXCLUDED.preferred_teams,
                    timezone = EXCLUDED.timezone,
                    updated_at = EXCLUDED.updated_at,
                    is_active = EXCLUDED.is_active
                """,
                profile.user_id,
                profile.username,
                profile.email,
                profile.preferred_sports,
                profile.preferred_teams,
                profile.timezone,
                profile.created_at,
                profile.updated_at,
                profile.is_active,
            )
    
    async def get_by_id(self, user_id: UUID) -> Optional[UserProfile]:
        """Retrieve a user profile by ID."""
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM user_profiles WHERE user_id = $1",
                user_id,
            )
            return self._row_to_profile(row) if row else None
    
    async def get_by_email(self, email: str) -> Optional[UserProfile]:
        """Retrieve a user profile by email."""
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM user_profiles WHERE email = $1",
                email,
            )
            return self._row_to_profile(row) if row else None
    
    async def delete(self, user_id: UUID) -> None:
        """Delete a user profile."""
        async with self._pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM user_profiles WHERE user_id = $1",
                user_id,
            )
    
    def _row_to_profile(self, row) -> UserProfile:
        """Convert database row to UserProfile entity."""
        return UserProfile(
            user_id=row["user_id"],
            username=row["username"],
            email=row["email"],
            preferred_sports=row["preferred_sports"],
            preferred_teams=row["preferred_teams"],
            timezone=row["timezone"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            is_active=row["is_active"],
        )


class PostgresSessionRepository(ISessionRepository):
    """PostgreSQL implementation of session repository."""
    
    def __init__(self, connection_pool: asyncpg.Pool):
        """Initialize with database connection pool."""
        self._pool = connection_pool
    
    async def save(self, session: Session) -> None:
        """Save or update a session."""
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO sessions (
                    session_id, user_id, created_at, last_activity_at,
                    is_active, total_tokens_used, message_count
                ) VALUES ($1, $2, $3, $4, $5, $6, $7)
                ON CONFLICT (session_id) DO UPDATE SET
                    last_activity_at = EXCLUDED.last_activity_at,
                    is_active = EXCLUDED.is_active,
                    total_tokens_used = EXCLUDED.total_tokens_used,
                    message_count = EXCLUDED.message_count
                """,
                session.session_id,
                session.user_id,
                session.created_at,
                session.last_activity_at,
                session.is_active,
                session.total_tokens_used,
                session.message_count,
            )
    
    async def get_by_id(self, session_id: UUID) -> Optional[Session]:
        """Retrieve a session by ID."""
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM sessions WHERE session_id = $1",
                session_id,
            )
            return self._row_to_session(row) if row else None
    
    async def get_by_user(self, user_id: UUID, active_only: bool = True) -> List[Session]:
        """Retrieve sessions for a user."""
        async with self._pool.acquire() as conn:
            query = "SELECT * FROM sessions WHERE user_id = $1"
            if active_only:
                query += " AND is_active = true"
            query += " ORDER BY last_activity_at DESC"
            
            rows = await conn.fetch(query, user_id)
            return [self._row_to_session(row) for row in rows]
    
    async def delete(self, session_id: UUID) -> None:
        """Delete a session."""
        async with self._pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM sessions WHERE session_id = $1",
                session_id,
            )
    
    def _row_to_session(self, row) -> Session:
        """Convert database row to Session entity."""
        return Session(
            session_id=row["session_id"],
            user_id=row["user_id"],
            created_at=row["created_at"],
            last_activity_at=row["last_activity_at"],
            is_active=row["is_active"],
            total_tokens_used=row["total_tokens_used"],
            message_count=row["message_count"],
        )


class PostgresConversationalMemoryRepository(IConversationalMemoryRepository):
    """PostgreSQL implementation of conversational memory repository."""
    
    def __init__(self, connection_pool: asyncpg.Pool):
        """Initialize with database connection pool."""
        self._pool = connection_pool
    
    async def save(self, entry: ConversationalMemoryEntry) -> None:
        """Save a conversational memory entry."""
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO conversational_memory (
                    session_id, message_id, role, content, timestamp, token_count
                ) VALUES ($1, $2, $3, $4, $5, $6)
                """,
                entry.session_id,
                entry.message_id,
                entry.role,
                entry.content,
                entry.timestamp,
                entry.token_count,
            )
    
    async def get_by_session(
        self,
        session_id: UUID,
        limit: Optional[int] = None,
    ) -> List[ConversationalMemoryEntry]:
        """Retrieve conversational memory for a session."""
        async with self._pool.acquire() as conn:
            query = """
                SELECT * FROM conversational_memory 
                WHERE session_id = $1 
                ORDER BY timestamp ASC
            """
            if limit:
                query += f" LIMIT {limit}"
            
            rows = await conn.fetch(query, session_id)
            return [self._row_to_entry(row) for row in rows]
    
    async def delete_by_session(self, session_id: UUID) -> None:
        """Delete conversational memory for a session."""
        async with self._pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM conversational_memory WHERE session_id = $1",
                session_id,
            )
    
    def _row_to_entry(self, row) -> ConversationalMemoryEntry:
        """Convert database row to ConversationalMemoryEntry."""
        return ConversationalMemoryEntry(
            session_id=row["session_id"],
            message_id=row["message_id"],
            role=row["role"],
            content=row["content"],
            timestamp=row["timestamp"],
            token_count=row["token_count"],
        )


class PostgresWorkflowMemoryRepository(IWorkflowMemoryRepository):
    """PostgreSQL implementation of workflow memory repository."""
    
    def __init__(self, connection_pool: asyncpg.Pool):
        """Initialize with database connection pool."""
        self._pool = connection_pool
    
    async def save(self, entry: WorkflowMemoryEntry) -> None:
        """Save a workflow memory entry."""
        import json
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO workflow_memory (
                    session_id, key, value, entity_type, timestamp, metadata
                ) VALUES ($1, $2, $3, $4, $5, $6::jsonb)
                ON CONFLICT (session_id, key) DO UPDATE SET
                    value = EXCLUDED.value,
                    entity_type = EXCLUDED.entity_type,
                    timestamp = EXCLUDED.timestamp,
                    metadata = EXCLUDED.metadata
                """,
                entry.session_id,
                entry.key,
                entry.value,
                entry.entity_type,
                entry.timestamp,
                json.dumps(entry.metadata),
            )
    
    async def get_by_session(self, session_id: UUID) -> List[WorkflowMemoryEntry]:
        """Retrieve workflow memory for a session."""
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM workflow_memory 
                WHERE session_id = $1 
                ORDER BY timestamp DESC
                """,
                session_id,
            )
            return [self._row_to_entry(row) for row in rows]
    
    async def get_by_key(self, session_id: UUID, key: str) -> Optional[WorkflowMemoryEntry]:
        """Retrieve a specific workflow memory entry."""
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM workflow_memory WHERE session_id = $1 AND key = $2",
                session_id,
                key,
            )
            return self._row_to_entry(row) if row else None
    
    async def delete_by_session(self, session_id: UUID) -> None:
        """Delete workflow memory for a session."""
        async with self._pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM workflow_memory WHERE session_id = $1",
                session_id,
            )
    
    def _row_to_entry(self, row) -> WorkflowMemoryEntry:
        """Convert database row to WorkflowMemoryEntry."""
        return WorkflowMemoryEntry(
            session_id=row["session_id"],
            key=row["key"],
            value=row["value"],
            entity_type=row["entity_type"],
            timestamp=row["timestamp"],
            metadata=row["metadata"],
        )


class PostgresEpisodicMemoryRepository(IEpisodicMemoryRepository):
    """PostgreSQL implementation of episodic memory repository."""
    
    def __init__(self, connection_pool: asyncpg.Pool):
        """Initialize with database connection pool."""
        self._pool = connection_pool
    
    async def save(self, entry: EpisodicMemoryEntry) -> None:
        """Save an episodic memory entry."""
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO episodic_memory (
                    session_id, user_id, summary, start_time, end_time,
                    message_count, key_entities
                ) VALUES ($1, $2, $3, $4, $5, $6, $7)
                """,
                entry.session_id,
                entry.user_id,
                entry.summary,
                entry.start_time,
                entry.end_time,
                entry.message_count,
                entry.key_entities,
            )
    
    async def get_by_user(
        self,
        user_id: UUID,
        limit: Optional[int] = None,
    ) -> List[EpisodicMemoryEntry]:
        """Retrieve episodic memories for a user."""
        async with self._pool.acquire() as conn:
            query = """
                SELECT * FROM episodic_memory 
                WHERE user_id = $1 
                ORDER BY end_time DESC
            """
            if limit:
                query += f" LIMIT {limit}"
            
            rows = await conn.fetch(query, user_id)
            return [self._row_to_entry(row) for row in rows]
    
    async def get_by_session(self, session_id: UUID) -> Optional[EpisodicMemoryEntry]:
        """Retrieve episodic memory for a specific session."""
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM episodic_memory WHERE session_id = $1",
                session_id,
            )
            return self._row_to_entry(row) if row else None
    
    def _row_to_entry(self, row) -> EpisodicMemoryEntry:
        """Convert database row to EpisodicMemoryEntry."""
        return EpisodicMemoryEntry(
            session_id=row["session_id"],
            user_id=row["user_id"],
            summary=row["summary"],
            start_time=row["start_time"],
            end_time=row["end_time"],
            message_count=row["message_count"],
            key_entities=row["key_entities"],
        )
