"""
Presentation Layer: API Request/Response Models
Pydantic models for API validation and serialization.
"""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    user_id: UUID
    session_id: Optional[UUID] = None
    message: str = Field(..., min_length=1, max_length=5000)
    context: Optional[dict] = None


class Citation(BaseModel):
    """Citation model for response."""
    source: str
    entity: str
    id: str


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    session_id: UUID
    message: str
    citations: List[Citation]
    timestamp: datetime
    token_usage: int
    metadata: Optional[dict] = None


class CreateSessionRequest(BaseModel):
    """Request model for creating a session."""
    user_id: UUID


class SessionResponse(BaseModel):
    """Response model for session information."""
    session_id: UUID
    user_id: UUID
    created_at: datetime
    last_activity_at: datetime
    is_active: bool
    message_count: int
    total_tokens_used: int


class CreateProfileRequest(BaseModel):
    """Request model for creating a user profile."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    preferred_sports: Optional[List[str]] = None


class UpdateProfileRequest(BaseModel):
    """Request model for updating a user profile."""
    preferred_sports: Optional[List[str]] = None
    preferred_teams: Optional[List[str]] = None
    timezone: Optional[str] = None


class ProfileResponse(BaseModel):
    """Response model for user profile."""
    user_id: UUID
    username: str
    email: str
    preferred_sports: List[str]
    preferred_teams: List[str]
    timezone: str
    created_at: datetime


class ToolCapabilitiesResponse(BaseModel):
    """Response model for tool capabilities."""
    tools: List[dict]


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    timestamp: datetime
    version: str
    services: dict


class ErrorResponse(BaseModel):
    """Response model for errors."""
    error: str
    detail: Optional[str] = None
    timestamp: datetime
