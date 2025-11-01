"""
Presentation Layer: FastAPI Dependencies
Dependency injection for API endpoints.
"""
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from ...application.interfaces import ILLMProvider, ISessionRepository, IUserProfileRepository
from ...application.use_cases import (
    ManageProfileUseCase,
    ManageSessionUseCase,
    ProcessChatMessageUseCase,
)
from ...domain.services import EntityResolver, MemoryManager
from ..container import Container


# Global container instance (initialized in main.py)
_container: Container = None


def set_container(container: Container) -> None:
    """Set the global container instance."""
    global _container
    _container = container


def get_container() -> Container:
    """Get the global container instance."""
    if _container is None:
        raise RuntimeError("Container not initialized")
    return _container


# Dependency providers
def get_user_profile_repository() -> IUserProfileRepository:
    """Get user profile repository from container."""
    return get_container().user_profile_repository


def get_session_repository() -> ISessionRepository:
    """Get session repository from container."""
    return get_container().session_repository


def get_memory_manager() -> MemoryManager:
    """Get memory manager from container."""
    return get_container().memory_manager


def get_entity_resolver() -> EntityResolver:
    """Get entity resolver from container."""
    return get_container().entity_resolver


def get_llm_provider() -> ILLMProvider:
    """Get LLM provider from container."""
    return get_container().llm_provider


def get_process_chat_use_case(
    session_repo: Annotated[ISessionRepository, Depends(get_session_repository)],
    memory_manager: Annotated[MemoryManager, Depends(get_memory_manager)],
    entity_resolver: Annotated[EntityResolver, Depends(get_entity_resolver)],
    llm_provider: Annotated[ILLMProvider, Depends(get_llm_provider)],
) -> ProcessChatMessageUseCase:
    """Get process chat message use case."""
    return ProcessChatMessageUseCase(
        session_repo,
        memory_manager,
        entity_resolver,
        llm_provider,
    )


def get_manage_session_use_case(
    session_repo: Annotated[ISessionRepository, Depends(get_session_repository)],
) -> ManageSessionUseCase:
    """Get manage session use case."""
    return ManageSessionUseCase(session_repo)


def get_manage_profile_use_case(
    profile_repo: Annotated[IUserProfileRepository, Depends(get_user_profile_repository)],
) -> ManageProfileUseCase:
    """Get manage profile use case."""
    return ManageProfileUseCase(profile_repo)


# Authentication dependency (placeholder)
async def verify_token(authorization: str = Header(None)) -> str:
    """
    Verify JWT token from Authorization header.
    Returns user_id if valid, raises HTTPException if invalid.
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
        )
    
    # Extract token from "Bearer <token>"
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError("Invalid authentication scheme")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format",
        )
    
    # TODO: Implement actual JWT verification
    # For now, return a placeholder
    # In production, decode JWT and extract user_id
    return "user_id_from_token"
