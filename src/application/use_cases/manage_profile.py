"""
Application Use Case: Manage Profile
Handles user profile operations.
"""
from typing import List, Optional
from uuid import UUID

from ...domain.entities import UserProfile
from ..dtos import ProfileDTO
from ..interfaces import IUserProfileRepository


class ManageProfileUseCase:
    """
    Use case for managing user profiles.
    Handles profile creation, updates, and retrieval.
    """
    
    def __init__(self, profile_repository: IUserProfileRepository):
        """Initialize use case with profile repository."""
        self._profile_repository = profile_repository
    
    async def create_profile(
        self,
        username: str,
        email: str,
        preferred_sports: Optional[List[str]] = None,
    ) -> ProfileDTO:
        """Create a new user profile."""
        profile = UserProfile.create(username, email, preferred_sports)
        await self._profile_repository.save(profile)
        return self._to_dto(profile)
    
    async def get_profile(self, user_id: UUID) -> Optional[ProfileDTO]:
        """Retrieve a user profile by ID."""
        profile = await self._profile_repository.get_by_id(user_id)
        return self._to_dto(profile) if profile else None
    
    async def get_profile_by_email(self, email: str) -> Optional[ProfileDTO]:
        """Retrieve a user profile by email."""
        profile = await self._profile_repository.get_by_email(email)
        return self._to_dto(profile) if profile else None
    
    async def update_preferences(
        self,
        user_id: UUID,
        preferred_sports: Optional[List[str]] = None,
        preferred_teams: Optional[List[str]] = None,
        timezone: Optional[str] = None,
    ) -> Optional[ProfileDTO]:
        """Update user preferences."""
        profile = await self._profile_repository.get_by_id(user_id)
        if not profile:
            return None
        
        if preferred_sports is not None:
            profile.preferred_sports = preferred_sports
        
        if preferred_teams is not None:
            profile.preferred_teams = preferred_teams
        
        if timezone is not None:
            profile.update_timezone(timezone)
        
        await self._profile_repository.save(profile)
        return self._to_dto(profile)
    
    async def add_preferred_sport(self, user_id: UUID, sport: str) -> Optional[ProfileDTO]:
        """Add a sport to user's preferences."""
        profile = await self._profile_repository.get_by_id(user_id)
        if not profile:
            return None
        
        profile.add_preferred_sport(sport)
        await self._profile_repository.save(profile)
        return self._to_dto(profile)
    
    async def add_preferred_team(self, user_id: UUID, team: str) -> Optional[ProfileDTO]:
        """Add a team to user's preferences."""
        profile = await self._profile_repository.get_by_id(user_id)
        if not profile:
            return None
        
        profile.add_preferred_team(team)
        await self._profile_repository.save(profile)
        return self._to_dto(profile)
    
    def _to_dto(self, profile: UserProfile) -> ProfileDTO:
        """Convert profile entity to DTO."""
        return ProfileDTO(
            user_id=profile.user_id,
            username=profile.username,
            email=profile.email,
            preferred_sports=profile.preferred_sports,
            preferred_teams=profile.preferred_teams,
            timezone=profile.timezone,
            created_at=profile.created_at,
        )
