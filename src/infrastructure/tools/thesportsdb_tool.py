"""
Infrastructure: TheSportsDB API Tool
Concrete implementation for TheSportsDB free sports data API.
"""
from typing import List, Optional

import aiohttp

from ...domain.value_objects import Match
from .base_tool import BaseSportsTool


class TheSportsDBTool(BaseSportsTool):
    """
    TheSportsDB API tool for retrieving sports data.
    Uses the free v1 API with comprehensive sports coverage.
    """
    
    def __init__(self, api_key: str = "3"):
        """Initialize TheSportsDB tool with API key (default '3' for testing)."""
        super().__init__("TheSportsDB", api_key)
        self._base_url = "https://www.thesportsdb.com/api/v1/json"
        self._api_key = api_key  # Free tier uses '3' for testing
    
    def capabilities(self) -> dict:
        """Return tool capabilities."""
        return {
            "name": self._tool_name,
            "sports": ["all"],  # Supports all sports
            "features": [
                "team_search",
                "player_search",
                "event_lookup",
                "league_info",
                "team_details",
            ],
            "data_types": ["teams", "players", "events", "leagues"],
        }
    
    async def discover(self, query: str) -> List[Match]:
        """Discover entities matching the query."""
        matches = []
        
        # Try to discover teams
        team_matches = await self._search_teams(query)
        matches.extend(team_matches)
        
        # Try to discover players
        player_matches = await self._search_players(query)
        matches.extend(player_matches)
        
        # Sort by confidence and return top matches
        matches.sort(key=lambda m: m.confidence, reverse=True)
        return matches[:10]  # Return top 10 matches
    
    async def fetch_by_id(self, entity_id: str, fields: Optional[List[str]] = None) -> dict:
        """Fetch entity data by ID."""
        # Parse entity_id format: "type:id" (e.g., "team:133604" or "player:34145937")
        parts = entity_id.split(":")
        if len(parts) != 2:
            return {"error": "Invalid entity ID format", "available": False}
        
        entity_type, internal_id = parts
        
        if entity_type == "team":
            return await self._lookup_team(internal_id, fields)
        elif entity_type == "player":
            return await self._lookup_player(internal_id, fields)
        elif entity_type == "event":
            return await self._lookup_event(internal_id, fields)
        
        return {"error": "Unsupported entity type", "available": False}
    
    async def _search_teams(self, query: str) -> List[Match]:
        """Search for teams matching the query."""
        try:
            url = f"{self._base_url}/{self._api_key}/searchteams.php"
            params = {"t": query}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status != 200:
                        return []
                    
                    data = await response.json()
                    teams = data.get("teams", [])
                    
                    if not teams:
                        return []
                    
                    matches = []
                    for team in teams:
                        if not team:  # Skip null entries
                            continue
                        
                        team_name = team.get("strTeam", "")
                        team_id = team.get("idTeam", "")
                        
                        confidence = self._calculate_confidence(query, team_name)
                        
                        match = self._create_match(
                            entity_id=f"team:{team_id}",
                            entity_type="team",
                            name=team_name,
                            confidence=confidence,
                            sport=team.get("strSport", ""),
                            league=team.get("strLeague", ""),
                            alternate_name=team.get("strAlternate", ""),
                            year_formed=team.get("intFormedYear", ""),
                        )
                        matches.append(match)
                    
                    return matches
        
        except Exception as e:
            return []
    
    async def _search_players(self, query: str) -> List[Match]:
        """Search for players matching the query."""
        try:
            url = f"{self._base_url}/{self._api_key}/searchplayers.php"
            params = {"p": query}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status != 200:
                        return []
                    
                    data = await response.json()
                    players = data.get("player", [])
                    
                    if not players:
                        return []
                    
                    matches = []
                    for player in players:
                        if not player:  # Skip null entries
                            continue
                        
                        player_name = player.get("strPlayer", "")
                        player_id = player.get("idPlayer", "")
                        
                        confidence = self._calculate_confidence(query, player_name)
                        
                        match = self._create_match(
                            entity_id=f"player:{player_id}",
                            entity_type="player",
                            name=player_name,
                            confidence=confidence,
                            sport=player.get("strSport", ""),
                            team=player.get("strTeam", ""),
                            nationality=player.get("strNationality", ""),
                            position=player.get("strPosition", ""),
                        )
                        matches.append(match)
                    
                    return matches
        
        except Exception as e:
            return []
    
    async def _lookup_team(self, team_id: str, fields: Optional[List[str]]) -> dict:
        """Lookup detailed team data by ID."""
        try:
            url = f"{self._base_url}/{self._api_key}/lookupteam.php"
            params = {"id": team_id}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status != 200:
                        return {"error": "Team not found", "available": False}
                    
                    data = await response.json()
                    teams = data.get("teams", [])
                    
                    if not teams or not teams[0]:
                        return {"error": "Team not found", "available": False}
                    
                    team = teams[0]
                    
                    result = {
                        "type": "team",
                        "id": team_id,
                        "name": team.get("strTeam", ""),
                        "alternate_name": team.get("strAlternate", ""),
                        "sport": team.get("strSport", ""),
                        "league": team.get("strLeague", ""),
                        "stadium": team.get("strStadium", ""),
                        "location": team.get("strStadiumLocation", ""),
                        "description": team.get("strDescriptionEN", ""),
                        "year_formed": team.get("intFormedYear", ""),
                        "badge": team.get("strBadge", ""),
                        "logo": team.get("strLogo", ""),
                        "website": team.get("strWebsite", ""),
                        "available": True,
                    }
                    
                    return result
        
        except Exception as e:
            return {"error": str(e), "available": False}
    
    async def _lookup_player(self, player_id: str, fields: Optional[List[str]]) -> dict:
        """Lookup detailed player data by ID."""
        try:
            url = f"{self._base_url}/{self._api_key}/lookupplayer.php"
            params = {"id": player_id}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status != 200:
                        return {"error": "Player not found", "available": False}
                    
                    data = await response.json()
                    players = data.get("players", [])
                    
                    if not players or not players[0]:
                        return {"error": "Player not found", "available": False}
                    
                    player = players[0]
                    
                    result = {
                        "type": "player",
                        "id": player_id,
                        "name": player.get("strPlayer", ""),
                        "sport": player.get("strSport", ""),
                        "team": player.get("strTeam", ""),
                        "nationality": player.get("strNationality", ""),
                        "position": player.get("strPosition", ""),
                        "birth_date": player.get("dateBorn", ""),
                        "height": player.get("strHeight", ""),
                        "weight": player.get("strWeight", ""),
                        "description": player.get("strDescriptionEN", ""),
                        "thumb": player.get("strThumb", ""),
                        "cutout": player.get("strCutout", ""),
                        "available": True,
                    }
                    
                    return result
        
        except Exception as e:
            return {"error": str(e), "available": False}
    
    async def _lookup_event(self, event_id: str, fields: Optional[List[str]]) -> dict:
        """Lookup detailed event/game data by ID."""
        try:
            url = f"{self._base_url}/{self._api_key}/lookupevent.php"
            params = {"id": event_id}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status != 200:
                        return {"error": "Event not found", "available": False}
                    
                    data = await response.json()
                    events = data.get("events", [])
                    
                    if not events or not events[0]:
                        return {"error": "Event not found", "available": False}
                    
                    event = events[0]
                    
                    result = {
                        "type": "event",
                        "id": event_id,
                        "name": event.get("strEvent", ""),
                        "sport": event.get("strSport", ""),
                        "league": event.get("strLeague", ""),
                        "home_team": event.get("strHomeTeam", ""),
                        "away_team": event.get("strAwayTeam", ""),
                        "home_score": event.get("intHomeScore", ""),
                        "away_score": event.get("intAwayScore", ""),
                        "date": event.get("dateEvent", ""),
                        "time": event.get("strTime", ""),
                        "venue": event.get("strVenue", ""),
                        "status": event.get("strStatus", ""),
                        "available": True,
                    }
                    
                    return result
        
        except Exception as e:
            return {"error": str(e), "available": False}
