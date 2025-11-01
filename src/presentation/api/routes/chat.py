"""
Presentation Layer: Chat Routes
FastAPI endpoints for chat functionality.
"""
import logging
import traceback
from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from ....application.dtos import ChatRequestDTO
from ....application.use_cases import ProcessChatMessageUseCase
from ..dependencies import get_process_chat_use_case
from ..models import ChatRequest, ChatResponse, Citation, ErrorResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post(
    "",
    response_model=ChatResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def send_message(
    request: ChatRequest,
    use_case: Annotated[ProcessChatMessageUseCase, Depends(get_process_chat_use_case)],
) -> ChatResponse:
    """
    Send a chat message and receive a response.
    
    This endpoint processes a user's message, resolves entities, retrieves context,
    and generates an AI response with citations.
    """
    try:
        # Convert request to DTO
        dto = ChatRequestDTO(
            user_id=request.user_id,
            session_id=request.session_id,
            message=request.message,
            context=request.context,
        )
        
        # Execute use case
        response_dto = await use_case.execute(dto)
        
        # Convert citations
        citations = [
            Citation(
                source=c["source"],
                entity=c["entity"],
                id=c["id"],
            )
            for c in response_dto.citations
        ]
        
        # Return response
        return ChatResponse(
            session_id=response_dto.session_id,
            message=response_dto.message,
            citations=citations,
            timestamp=response_dto.timestamp,
            token_usage=response_dto.token_usage,
            metadata=response_dto.metadata,
        )
    
    except Exception as e:
        # Log the full error with traceback
        logger.error(f"Error processing chat message: {str(e)}")
        logger.error(f"Full traceback:\n{traceback.format_exc()}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing message: {str(e)}",
        )
