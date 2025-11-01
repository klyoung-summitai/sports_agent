"""
Presentation Layer: Session Routes
FastAPI endpoints for session management.
"""
from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from ....application.use_cases import ManageSessionUseCase
from ..dependencies import get_manage_session_use_case
from ..models import CreateSessionRequest, ErrorResponse, SessionResponse

router = APIRouter(prefix="/session", tags=["session"])


@router.post(
    "",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
    responses={500: {"model": ErrorResponse}},
)
async def create_session(
    request: CreateSessionRequest,
    use_case: Annotated[ManageSessionUseCase, Depends(get_manage_session_use_case)],
) -> SessionResponse:
    """
    Create a new chat session for a user.
    """
    try:
        dto = await use_case.create_session(request.user_id)
        return SessionResponse(**dto.to_dict())
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating session: {str(e)}",
        )


@router.get(
    "/{session_id}",
    response_model=SessionResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def get_session(
    session_id: UUID,
    use_case: Annotated[ManageSessionUseCase, Depends(get_manage_session_use_case)],
) -> SessionResponse:
    """
    Retrieve session information by ID.
    """
    try:
        dto = await use_case.get_session(session_id)
        
        if not dto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found",
            )
        
        return SessionResponse(**dto.to_dict())
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving session: {str(e)}",
        )


@router.get(
    "/user/{user_id}",
    response_model=List[SessionResponse],
    responses={500: {"model": ErrorResponse}},
)
async def get_user_sessions(
    user_id: UUID,
    use_case: Annotated[ManageSessionUseCase, Depends(get_manage_session_use_case)],
    active_only: bool = True,
) -> List[SessionResponse]:
    """
    Retrieve all sessions for a user.
    """
    try:
        dtos = await use_case.get_user_sessions(user_id, active_only)
        return [SessionResponse(**dto.to_dict()) for dto in dtos]
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving sessions: {str(e)}",
        )


@router.delete(
    "/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def end_session(
    session_id: UUID,
    use_case: Annotated[ManageSessionUseCase, Depends(get_manage_session_use_case)],
) -> None:
    """
    End a session.
    """
    try:
        success = await use_case.end_session(session_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found",
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error ending session: {str(e)}",
        )
