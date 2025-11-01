"""
Infrastructure: Mock Sports Tool
Mock implementation for testing and development.
"""
from typing import List, Optional

from ...domain.value_objects import Match
from .base_tool import BaseSportsTool


class MockSportsTool(BaseSportsTool):
    """
    Mock sports data tool for testing.
    Returns predefined data without external API calls.
    """
    
    def __init__(self):
        """Initialize mock tool with sample data."""
        super().__init__("MockSports")
        self._mock_teams = {
            "lakers": {
                "id": "basketball:team:lakers",
                "name": "Los Angeles Lakers",
                "type": "team",
                "sport": "basketball",
                "league": "NBA",
                "wins": 45,
                "losses": 37,
            },
            "warriors": {
                "id": "basketball:team:warriors",
                "name": "Golden State Warriors",
                "type": "team",
                "sport": "basketball",
                "league": "NBA",
                "wins": 44,
                "losses": 38,
            },
            "patriots": {
                "id": "football:team:patriots",
                "name": "New England Patriots",
                "type": "team",
                "sport": "football",
                "league": "NFL",
                "wins": 11,
                "losses": 6,
            },
            "yankees": {
                "id": "baseball:team:yankees",
                "name": "New York Yankees",
                "type": "team",
                "sport": "baseball",
                "league": "MLB",
                "wins": 99,
                "losses": 63,
            },
        }
    
    def capabilities(self) -> dict:
        """Return tool capabilities."""
        return {
            "name": self._tool_name,
            "sports": ["basketball", "football", "baseball"],
            "features": ["team_search", "mock_data"],
            "data_types": ["teams"],
        }
    
    async def discover(self, query: str) -> List[Match]:
        """Discover entities matching the query."""
        matches = []
        query_norm = self._normalize_query(query)
        
        for key, team_data in self._mock_teams.items():
            team_name = team_data["name"]
            confidence = self._calculate_confidence(query, team_name)
            
            if confidence > 0.3:
                match = self._create_match(
                    entity_id=team_data["id"],
                    entity_type="team",
                    name=team_name,
                    confidence=confidence,
                    sport=team_data["sport"],
                    league=team_data["league"],
                )
                matches.append(match)
        
        matches.sort(key=lambda m: m.confidence, reverse=True)
        return matches
    
    async def fetch_by_id(self, entity_id: str, fields: Optional[List[str]] = None) -> dict:
        """Fetch entity data by ID."""
        # Find team by ID
        for team_data in self._mock_teams.values():
            if team_data["id"] == entity_id:
                result = team_data.copy()
                result["available"] = True
                return result
        
        return {
            "error": "Entity not found",
            "available": False,
        }
