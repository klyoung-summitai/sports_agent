"""
Infrastructure: Rate Limiter
Implements rate limiting using Redis.
"""
from datetime import datetime, timedelta
from typing import Optional

from ...domain.services import ICacheService


class RateLimiter:
    """
    Rate limiter using sliding window algorithm.
    Prevents abuse by limiting requests per time window.
    """
    
    def __init__(
        self,
        cache_service: ICacheService,
        max_requests: int = 60,
        window_seconds: int = 60,
    ):
        """
        Initialize rate limiter.
        
        Args:
            cache_service: Cache service for storing request counts
            max_requests: Maximum requests allowed in window
            window_seconds: Time window in seconds
        """
        self._cache = cache_service
        self._max_requests = max_requests
        self._window_seconds = window_seconds
    
    async def is_allowed(self, identifier: str) -> bool:
        """
        Check if a request is allowed for the identifier.
        
        Args:
            identifier: Unique identifier (e.g., user_id, IP address)
        
        Returns:
            True if allowed, False if rate limit exceeded
        """
        key = f"rate_limit:{identifier}"
        
        # Get current count
        count_str = await self._cache.get(key)
        current_count = int(count_str) if count_str else 0
        
        if current_count >= self._max_requests:
            return False
        
        # Increment count
        new_count = await self._cache.increment(key)
        
        # Set expiry on first request
        if new_count == 1:
            await self._cache.set(key, str(new_count), self._window_seconds)
        
        return True
    
    async def get_remaining(self, identifier: str) -> int:
        """
        Get remaining requests for the identifier.
        
        Args:
            identifier: Unique identifier
        
        Returns:
            Number of remaining requests
        """
        key = f"rate_limit:{identifier}"
        count_str = await self._cache.get(key)
        current_count = int(count_str) if count_str else 0
        
        remaining = max(0, self._max_requests - current_count)
        return remaining
    
    async def reset(self, identifier: str) -> None:
        """
        Reset rate limit for an identifier.
        
        Args:
            identifier: Unique identifier
        """
        key = f"rate_limit:{identifier}"
        await self._cache.delete(key)
