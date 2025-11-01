"""
Infrastructure: Redis Cache Implementation
Concrete implementation of caching service using Redis.
"""
from typing import Optional

import redis.asyncio as redis

from ...domain.services import ICacheService


class RedisCacheService(ICacheService):
    """
    Redis implementation of cache service.
    Provides fast in-memory caching for entity resolution and temporary data.
    """
    
    def __init__(self, redis_client: redis.Redis):
        """Initialize with Redis client."""
        self._client = redis_client
    
    async def get(self, key: str) -> Optional[str]:
        """Get a value from cache."""
        try:
            value = await self._client.get(key)
            return value.decode('utf-8') if value else None
        except Exception as e:
            # Log error but don't fail - cache misses are acceptable
            return None
    
    async def set(self, key: str, value: str, ttl_seconds: int = 3600) -> None:
        """Set a value in cache with TTL."""
        try:
            await self._client.setex(key, ttl_seconds, value)
        except Exception as e:
            # Log error but don't fail - cache writes are best-effort
            pass
    
    async def delete(self, key: str) -> None:
        """Delete a value from cache."""
        try:
            await self._client.delete(key)
        except Exception as e:
            # Log error but don't fail
            pass
    
    async def exists(self, key: str) -> bool:
        """Check if a key exists in cache."""
        try:
            return await self._client.exists(key) > 0
        except Exception:
            return False
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment a counter in cache."""
        try:
            return await self._client.incrby(key, amount)
        except Exception:
            return 0
    
    async def set_with_expiry(self, key: str, value: str, expire_at_timestamp: int) -> None:
        """Set a value with absolute expiry timestamp."""
        try:
            await self._client.set(key, value, exat=expire_at_timestamp)
        except Exception:
            pass
    
    async def get_many(self, keys: list[str]) -> dict[str, Optional[str]]:
        """Get multiple values from cache."""
        try:
            values = await self._client.mget(keys)
            return {
                key: value.decode('utf-8') if value else None
                for key, value in zip(keys, values)
            }
        except Exception:
            return {key: None for key in keys}
    
    async def set_many(self, mapping: dict[str, str], ttl_seconds: int = 3600) -> None:
        """Set multiple values in cache."""
        try:
            pipe = self._client.pipeline()
            for key, value in mapping.items():
                pipe.setex(key, ttl_seconds, value)
            await pipe.execute()
        except Exception:
            pass
    
    async def clear_pattern(self, pattern: str) -> int:
        """Clear all keys matching a pattern."""
        try:
            keys = []
            async for key in self._client.scan_iter(match=pattern):
                keys.append(key)
            
            if keys:
                return await self._client.delete(*keys)
            return 0
        except Exception:
            return 0
    
    async def ping(self) -> bool:
        """Check if Redis is accessible."""
        try:
            return await self._client.ping()
        except Exception:
            return False
