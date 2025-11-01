"""
Domain Entity: UserProfile
Represents a user's profile with preferences and isolation guarantees.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class UserProfile:
    """
    User profile entity encapsulating user preferences and identity.
    Ensures per-user isolation and preference management.
    """
    user_id: UUID
    username: str
    email: str
    preferred_sports: list[str] = field(default_factory=list)
    preferred_teams: list[str] = field(default_factory=list)
    timezone: str = "UTC"
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True
    
    @staticmethod
    def create(username: str, email: str, preferred_sports: Optional[list[str]] = None) -> 'UserProfile':
        """Factory method to create a new user profile."""
        return UserProfile(
            user_id=uuid4(),
            username=username,
            email=email,
            preferred_sports=preferred_sports or [],
            preferred_teams=[],
        )
    
    def add_preferred_sport(self, sport: str) -> None:
        """Add a sport to user's preferences."""
        if sport not in self.preferred_sports:
            self.preferred_sports.append(sport)
            self.updated_at = datetime.utcnow()
    
    def add_preferred_team(self, team: str) -> None:
        """Add a team to user's preferences."""
        if team not in self.preferred_teams:
            self.preferred_teams.append(team)
            self.updated_at = datetime.utcnow()
    
    def remove_preferred_sport(self, sport: str) -> None:
        """Remove a sport from user's preferences."""
        if sport in self.preferred_sports:
            self.preferred_sports.remove(sport)
            self.updated_at = datetime.utcnow()
    
    def remove_preferred_team(self, team: str) -> None:
        """Remove a team from user's preferences."""
        if team in self.preferred_teams:
            self.preferred_teams.remove(team)
            self.updated_at = datetime.utcnow()
    
    def update_timezone(self, timezone: str) -> None:
        """Update user's timezone preference."""
        self.timezone = timezone
        self.updated_at = datetime.utcnow()
    
    def deactivate(self) -> None:
        """Deactivate the user profile."""
        self.is_active = False
        self.updated_at = datetime.utcnow()
    
    def activate(self) -> None:
        """Activate the user profile."""
        self.is_active = True
        self.updated_at = datetime.utcnow()
