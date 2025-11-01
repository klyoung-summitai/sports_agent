"""
Infrastructure: ESPN API Tool
Concrete implementation for ESPN sports data.
"""
from datetime import datetime
from typing import List, Optional

import aiohttp

from ...domain.value_objects import Match
from .base_tool import BaseSportsTool


class ESPNTool(BaseSportsTool):
    """
    ESPN API tool for retrieving sports data.
    Supports multiple sports and provides comprehensive statistics.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize ESPN tool."""
        super().__init__("ESPN", api_key)
        self._base_url = "https://site.api.espn.com/apis/site/v2/sports"
        self._supported_sports = ["football", "basketball", "baseball", "hockey", "soccer"]
    
    def capabilities(self) -> dict:
        """Return tool capabilities."""
        return {
            "name": self._tool_name,
            "sports": self._supported_sports,
            "features": [
                "team_search",
                "player_search",
                "game_scores",
                "standings",
                "statistics",
            ],
            "data_types": ["teams", "players", "games", "scores"],
        }
    
    async def discover(self, query: str) -> List[Match]:
        """Discover entities matching the query."""
        matches = []
        
        # Try to discover teams across all supported sports
        for sport in self._supported_sports:
            sport_matches = await self._discover_teams(query, sport)
            matches.extend(sport_matches)
        
        # Sort by confidence and return top matches
        matches.sort(key=lambda m: m.confidence, reverse=True)
        return matches[:5]  # Return top 5 matches
    
    async def fetch_by_id(self, entity_id: str, fields: Optional[List[str]] = None) -> dict:
        """Fetch entity data by ID."""
        # Parse entity_id format: "sport:type:id" (e.g., "football:team:123")
        parts = entity_id.split(":")
        if len(parts) != 3:
            return {"error": "Invalid entity ID format"}
        
        sport, entity_type, internal_id = parts
        
        if entity_type == "team":
            return await self._fetch_team_data(sport, internal_id, fields)
        elif entity_type == "player":
            return await self._fetch_player_data(sport, internal_id, fields)
        elif entity_type == "game":
            return await self._fetch_game_data(sport, internal_id, fields)
        
        return {"error": "Unsupported entity type"}
    
    async def _discover_teams(self, query: str, sport: str) -> List[Match]:
        """Discover teams in a specific sport."""
        try:
            # ESPN API endpoint for teams
            league = self._get_league_for_sport(sport)
            url = f"{self._base_url}/{sport}/{league}/teams"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status != 200:
                        return []
                    
                    data = await response.json()
                    teams = data.get("sports", [{}])[0].get("leagues", [{}])[0].get("teams", [])
                    
                    matches = []
                    for team_data in teams:
                        team = team_data.get("team", {})
                        team_name = team.get("displayName", "")
                        team_id = team.get("id", "")
                        
                        confidence = self._calculate_confidence(query, team_name)
                        if confidence > 0.3:  # Threshold for relevance
                            match = self._create_match(
                                entity_id=f"{sport}:team:{team_id}",
                                entity_type="team",
                                name=team_name,
                                confidence=confidence,
                                sport=sport,
                                league=league,
                                abbreviation=team.get("abbreviation", ""),
                            )
                            matches.append(match)
                    
                    return matches
        
        except Exception as e:
            # Log error and return empty list
            return []
    
    async def _fetch_team_data(self, sport: str, team_id: str, fields: Optional[List[str]]) -> dict:
        """Fetch detailed team data."""
        try:
            league = self._get_league_for_sport(sport)
            url = f"{self._base_url}/{sport}/{league}/teams/{team_id}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status != 200:
                        return {"error": "Team not found", "available": False}
                    
                    data = await response.json()
                    team = data.get("team", {})
                    
                    result = {
                        "type": "team",
                        "id": team_id,
                        "name": team.get("displayName", ""),
                        "abbreviation": team.get("abbreviation", ""),
                        "sport": sport,
                        "league": league,
                        "location": team.get("location", ""),
                        "color": team.get("color", ""),
                        "logo": team.get("logos", [{}])[0].get("href", ""),
                        "available": True,
                    }
                    
                    # Add record if available
                    record = team.get("record", {})
                    if record:
                        result["record"] = {
                            "wins": record.get("items", [{}])[0].get("stats", [{}])[0].get("value", 0),
                            "losses": record.get("items", [{}])[0].get("stats", [{}])[1].get("value", 0),
                        }
                    
                    return result
        
        except Exception as e:
            return {"error": str(e), "available": False}
    
    async def _fetch_player_data(self, sport: str, player_id: str, fields: Optional[List[str]]) -> dict:
        """Fetch detailed player data."""
        # Placeholder - would implement similar to team data
        return {
            "type": "player",
            "id": player_id,
            "sport": sport,
            "available": False,
            "message": "Player data not yet implemented",
        }
    
    async def _fetch_game_data(self, sport: str, game_id: str, fields: Optional[List[str]]) -> dict:
        """Fetch detailed game data."""
        # Placeholder - would implement similar to team data
        return {
            "type": "game",
            "id": game_id,
            "sport": sport,
            "available": False,
            "message": "Game data not yet implemented",
        }
    
    def _get_league_for_sport(self, sport: str) -> str:
        """Map sport to primary league."""
        league_map = {
            "football": "nfl",
            "basketball": "nba",
            "baseball": "mlb",
            "hockey": "nhl",
            "soccer": "usa.1",  # MLS
        }
        return league_map.get(sport, "")
