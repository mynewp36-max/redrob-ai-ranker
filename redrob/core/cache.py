"""
Cache Manager.

Provides file-based and memory-based caching with automatic invalidation.
"""

import os
import json
import time
from typing import Any, Dict, Optional, Tuple

from redrob.core.logger import logger

class CacheManager:
    """
    Manages caching of data in memory and on disk.
    Supports TTL (Time-To-Live) based automatic invalidation.
    """
    def __init__(self, cache_dir: str = ".cache", default_ttl: int = 3600) -> None:
        self.cache_dir = cache_dir
        self.default_ttl = default_ttl
        self._memory_cache: Dict[str, Tuple[Any, float]] = {}
        
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir, exist_ok=True)
            
        # Perform async-like or fast cleanup on initialization
        try:
            self.cleanup()
        except Exception as e:
            logger.warning(f"Initial cache cleanup failed: {e}")

    def _get_file_path(self, key: str) -> str:
        """Returns the file path for a given cache key."""
        # Sanitize key for file system
        safe_key = "".join(c if c.isalnum() else "_" for c in key)
        return os.path.join(self.cache_dir, f"{safe_key}.json")

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        Sets a value in both memory and file cache.
        
        Args:
            key: Cache key.
            value: Data to cache (must be JSON serializable).
            ttl: Time-To-Live in seconds. Defaults to self.default_ttl.
        """
        expiry_time = time.time() + (ttl if ttl is not None else self.default_ttl)
        
        # 1. Memory Cache
        self._memory_cache[key] = (value, expiry_time)
        
        # 2. File Cache
        file_path = self._get_file_path(key)
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump({"data": value, "expiry": expiry_time}, f)
        except Exception as e:
            logger.warning(f"Failed to write to file cache for key '{key}': {e}")

    def get(self, key: str) -> Optional[Any]:
        """
        Retrieves a value from cache. 
        Checks memory first, then falls back to file cache.
        Handles automatic invalidation if TTL has expired.
        """
        current_time = time.time()
        
        # 1. Check Memory Cache
        if key in self._memory_cache:
            value, expiry_time = self._memory_cache[key]
            if current_time < expiry_time:
                logger.debug(f"Memory cache hit for key '{key}'.")
                return value
            else:
                logger.debug(f"Memory cache expired for key '{key}'.")
                del self._memory_cache[key]

        # 2. Check File Cache
        file_path = self._get_file_path(key)
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    cached_data = json.load(f)
                    expiry_time = cached_data.get("expiry", 0)
                    if current_time < expiry_time:
                        logger.debug(f"File cache hit for key '{key}'.")
                        value = cached_data.get("data")
                        # Restore to memory cache
                        self._memory_cache[key] = (value, expiry_time)
                        return value
                    else:
                        logger.debug(f"File cache expired for key '{key}'.")
                        os.remove(file_path)
            except Exception as e:
                logger.warning(f"Failed to read file cache for key '{key}': {e}")

        return None

    def invalidate(self, key: str) -> None:
        """Manually invalidates a cache entry."""
        if key in self._memory_cache:
            del self._memory_cache[key]
            
        file_path = self._get_file_path(key)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as e:
                logger.warning(f"Failed to delete file cache for key '{key}': {e}")

    def clear(self) -> None:
        """Clears the entire memory cache."""
        self._memory_cache.clear()
        logger.info("Memory cache cleared.")
        # File cache is intentionally not cleared fully here to prevent accidental data loss,
        # but could be implemented if required.

    def cleanup(self, max_size_bytes: int = 500 * 1024 * 1024) -> None:
        """
        Removes expired file cache entries and enforces a maximum directory size.
        Uses file mtime for fast check without reading file contents.
        """
        if not os.path.exists(self.cache_dir):
            return
            
        current_time = time.time()
        files = []
        
        # 1. Purge expired files based on file mtime
        # Since TTL is 30 days (2,592,000 seconds), any file last modified > 30 days ago is expired.
        ttl_seconds = 2592000
        
        for filename in os.listdir(self.cache_dir):
            if not filename.endswith(".json"):
                continue
            file_path = os.path.join(self.cache_dir, filename)
            try:
                stat = os.stat(file_path)
                # Check modification time
                if current_time - stat.st_mtime >= ttl_seconds:
                    os.remove(file_path)
                    continue
                    
                files.append((file_path, stat.st_size, stat.st_mtime))
            except Exception:
                try:
                    os.remove(file_path)
                except OSError:
                    pass
                    
        # 2. Enforce size limits (LRU: oldest first)
        files.sort(key=lambda x: x[2])
        total_size = sum(f[1] for f in files)
        
        while total_size > max_size_bytes and files:
            file_to_remove, size, _ = files.pop(0)
            try:
                os.remove(file_to_remove)
                total_size -= size
            except OSError:
                pass

# Default singleton instance
cache = CacheManager()
