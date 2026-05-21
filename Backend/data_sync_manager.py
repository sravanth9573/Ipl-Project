# Backend/data_sync_manager.py
# Coordinates all API updates to prevent duplicate calls and manage caching

import time
import logging
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class DataSyncManager:
    """
    Coordinates API updates to minimize redundant calls.
    Implements smart caching with configurable TTLs per data type.
    """
    
    def __init__(self):
        self._last_fetch: Dict[str, float] = {}
        self._cache: Dict[str, Tuple[dict, float]] = {}
        # Minimum intervals between API calls (seconds)
        self._min_interval = {
            'live_matches': 5,
            'upcoming_matches': 30,
            'completed_matches': 30,
            'standings': 60,
            'weather': 900,
            'player_stats': 3600,
            'predictions': 30,
        }
    
    def should_update(self, key: str) -> bool:
        """
        Check if enough time has passed since last update.
        
        Args:
            key: The data key to check
            
        Returns:
            bool: True if update is needed
        """
        now = time.time()
        last = self._last_fetch.get(key, 0)
        min_interval = self._min_interval.get(key, 60)
        should = (now - last) > min_interval
        
        if should:
            logger.debug(f"Update allowed for {key} (interval: {min_interval}s)")
        else:
            remaining = min_interval - (now - last)
            logger.debug(f"Update blocked for {key} (retry in {remaining:.1f}s)")
        
        return should
    
    def mark_updated(self, key: str):
        """Record the timestamp of last update."""
        self._last_fetch[key] = time.time()
        logger.debug(f"Marked {key} as updated at {self._last_fetch[key]}")
    
    def cache_result(self, key: str, data: dict) -> None:
        """
        Cache result with timestamp.
        
        Args:
            key: The cache key
            data: The data to cache
        """
        self._cache[key] = (data, time.time())
        logger.debug(f"Cached {key} with {len(str(data))} bytes")
    
    def get_cached(self, key: str, max_age: Optional[int] = None) -> Optional[dict]:
        """
        Get cached data if still valid.
        
        Args:
            key: The cache key
            max_age: Maximum age in seconds (uses key's TTL if not specified)
            
        Returns:
            Cached data or None if not available/expired
        """
        if key not in self._cache:
            logger.debug(f"Cache miss for {key}")
            return None
        
        data, timestamp = self._cache[key]
        age = time.time() - timestamp
        
        # Use provided max_age or default TTL
        if max_age is None:
            max_age = self._min_interval.get(key, 60)
        
        if age > max_age:
            logger.debug(f"Cache expired for {key} (age: {age:.1f}s, max: {max_age}s)")
            return None
        
        logger.debug(f"Cache hit for {key} (age: {age:.1f}s)")
        return data
    
    def clear_cache(self, key: str) -> None:
        """Clear cache for specific key."""
        if key in self._cache:
            del self._cache[key]
            logger.debug(f"Cleared cache for {key}")
    
    def clear_all(self) -> None:
        """Clear all caches and reset last fetch times."""
        self._cache.clear()
        self._last_fetch.clear()
        logger.info("Cleared all caches")
    
    def get_stats(self) -> Dict:
        """Get cache statistics for monitoring."""
        return {
            "cached_keys": list(self._cache.keys()),
            "tracked_keys": list(self._last_fetch.keys()),
            "cache_size": sum(len(str(v[0])) for v in self._cache.values()),
            "total_cache_entries": len(self._cache),
        }


# Global instance - use in app.py
sync_manager = DataSyncManager()
