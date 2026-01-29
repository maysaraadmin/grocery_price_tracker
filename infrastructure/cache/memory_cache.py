"""
In-memory cache implementation.
"""

import time
import asyncio
from typing import Any, Optional, Dict
from threading import Lock
from collections import OrderedDict

from ...core.interfaces import CacheInterface

class MemoryCache(CacheInterface):
    """Thread-safe in-memory cache implementation."""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 300):
        self.max_size = max_size
        self.default_ttl = default_ttl
        self._cache: OrderedDict[str, Dict[str, Any]] = OrderedDict()
        self._lock = Lock()
        self._hits = 0
        self._misses = 0
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        with self._lock:
            if key in self._cache:
                item = self._cache[key]
                
                # Check if expired
                if item['expires_at'] > time.time():
                    # Move to end (LRU)
                    self._cache.move_to_end(key)
                    self._hits += 1
                    return item['value']
                else:
                    # Remove expired item
                    del self._cache[key]
                    self._misses += 1
                    return None
            else:
                self._misses += 1
                return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache."""
        if ttl is None:
            ttl = self.default_ttl
        
        expires_at = time.time() + ttl
        
        with self._lock:
            # Remove oldest item if cache is full
            if len(self._cache) >= self.max_size and key not in self._cache:
                self._cache.popitem(last=False)
            
            self._cache[key] = {
                'value': value,
                'expires_at': expires_at,
                'created_at': time.time()
            }
        
        return True
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
            return False
    
    async def clear(self) -> bool:
        """Clear all cache."""
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0
        return True
    
    def size(self) -> int:
        """Get cache size."""
        with self._lock:
            return len(self._cache)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self._hits + self._misses
        hit_rate = (self._hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'size': len(self._cache),
            'max_size': self.max_size,
            'hits': self._hits,
            'misses': self._misses,
            'hit_rate': hit_rate,
            'total_requests': total_requests
        }
    
    def cleanup_expired(self) -> int:
        """Remove expired items and return count of removed items."""
        current_time = time.time()
        expired_keys = []
        
        with self._lock:
            for key, item in self._cache.items():
                if item['expires_at'] <= current_time:
                    expired_keys.append(key)
            
            for key in expired_keys:
                del self._cache[key]
        
        return len(expired_keys)
    
    def get_expired_keys(self) -> list:
        """Get list of expired keys."""
        current_time = time.time()
        expired_keys = []
        
        with self._lock:
            for key, item in self._cache.items():
                if item['expires_at'] <= current_time:
                    expired_keys.append(key)
        
        return expired_keys
    
    def get_ttl(self, key: str) -> Optional[int]:
        """Get remaining TTL for a key."""
        with self._lock:
            if key in self._cache:
                item = self._cache[key]
                remaining = item['expires_at'] - time.time()
                return max(0, int(remaining))
            return None
    
    def extend_ttl(self, key: str, additional_ttl: int) -> bool:
        """Extend TTL for a key."""
        with self._lock:
            if key in self._cache:
                item = self._cache[key]
                item['expires_at'] += additional_ttl
                return True
            return False
    
    def get_keys(self, pattern: Optional[str] = None) -> list:
        """Get all keys, optionally filtered by pattern."""
        with self._lock:
            keys = list(self._cache.keys())
            
            if pattern:
                import fnmatch
                return [key for key in keys if fnmatch.fnmatch(key, pattern)]
            
            return keys
    
    def get_info(self, key: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a cache item."""
        with self._lock:
            if key in self._cache:
                item = self._cache[key]
                current_time = time.time()
                
                return {
                    'key': key,
                    'created_at': item['created_at'],
                    'expires_at': item['expires_at'],
                    'ttl': item['expires_at'] - current_time,
                    'is_expired': item['expires_at'] <= current_time,
                    'size': len(str(item['value']))
                }
            return None
