"""
Presentation Layer: Tools Routes
FastAPI endpoints for tool information.
"""
from typing import List

from fastapi import APIRouter, Depends

from ..dependencies import get_container
from ..models import ToolCapabilitiesResponse

router = APIRouter(prefix="/tools", tags=["tools"])


@router.get(
    "",
    response_model=ToolCapabilitiesResponse,
)
async def get_tool_capabilities() -> ToolCapabilitiesResponse:
    """
    Retrieve capabilities of all available sports data tools.
    """
    container = get_container()
    tools = container.tools
    
    capabilities = [tool.capabilities() for tool in tools]
    
    return ToolCapabilitiesResponse(tools=capabilities)
