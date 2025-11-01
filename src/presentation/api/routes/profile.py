"""
Presentation Layer: Profile Routes
FastAPI endpoints for user profile management.
"""
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from ....application.use_cases import ManageProfileUseCase
from ..dependencies import get_manage_profile_use_case
from ..models import (
    CreateProfileRequest,
    ErrorResponse,
    ProfileResponse,
    UpdateProfileRequest,
)

router = APIRouter(prefix="/profile", tags=["profile"])


@router.post(
    "",
    response_model=ProfileResponse,
    status_code=status.HTTP_201_CREATED,
    responses={500: {"model": ErrorResponse}},
)
async def create_profile(
    request: CreateProfileRequest,
    use_case: Annotated[ManageProfileUseCase, Depends(get_manage_profile_use_case)],
) -> ProfileResponse:
    """
    Create a new user profile.
    """
    try:
        dto = await use_case.create_profile(
            username=request.username,
            email=request.email,
            preferred_sports=request.preferred_sports,
        )
        return ProfileResponse(**dto.to_dict())
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating profile: {str(e)}",
        )


@router.get(
    "/{user_id}",
    response_model=ProfileResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def get_profile(
    user_id: UUID,
    use_case: Annotated[ManageProfileUseCase, Depends(get_manage_profile_use_case)],
) -> ProfileResponse:
    """
    Retrieve user profile by ID.
    """
    try:
        dto = await use_case.get_profile(user_id)
        
        if not dto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        
        return ProfileResponse(**dto.to_dict())
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving profile: {str(e)}",
        )


@router.put(
    "/{user_id}",
    response_model=ProfileResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def update_profile(
    user_id: UUID,
    request: UpdateProfileRequest,
    use_case: Annotated[ManageProfileUseCase, Depends(get_manage_profile_use_case)],
) -> ProfileResponse:
    """
    Update user profile preferences.
    """
    try:
        dto = await use_case.update_preferences(
            user_id=user_id,
            preferred_sports=request.preferred_sports,
            preferred_teams=request.preferred_teams,
            timezone=request.timezone,
        )
        
        if not dto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        
        return ProfileResponse(**dto.to_dict())
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating profile: {str(e)}",
        )
