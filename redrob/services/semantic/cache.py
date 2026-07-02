"""
Dedicated cache for embeddings using SHA256 hashes to prevent redundant API calls.
"""

import hashlib
from typing import List, Optional

from redrob.core.cache import cache
from redrob.core.logger import logger

class EmbeddingCache:
    """
    Caches vector embeddings based on a hash of the input text and provider name.
    """
    
    def __init__(self, provider_name: str) -> None:
        self.provider_name = provider_name

    def _generate_key(self, text: str) -> str:
        """Generates a stable cache key using SHA256."""
        encoded_text = f"{self.provider_name}::{text}".encode("utf-8")
        return "emb_" + hashlib.sha256(encoded_text).hexdigest()

    def get(self, text: str) -> Optional[List[float]]:
        """Retrieves an embedding from cache if it exists."""
        key = self._generate_key(text)
        
        # Check memory cache directly first for ultra-fast loop speed
        if key in cache._memory_cache:
            value, expiry_time = cache._memory_cache[key]
            import time
            if time.time() < expiry_time:
                logger.debug(f"Memory cache hit for {self.provider_name}.")
                return value
                
        if self.provider_name == "DummyEmbeddingProvider":
            # Bypass disk I/O completely for the dummy provider
            return None
            
        result = cache.get(key)
        if result is not None:
            logger.debug(f"Embedding cache hit for {self.provider_name}.")
        return result

    def set(self, text: str, vector: List[float]) -> None:
        """Stores an embedding in the cache."""
        key = self._generate_key(text)
        if self.provider_name == "DummyEmbeddingProvider":
            # For dummy provider, store only in memory cache to avoid severe disk I/O bottlenecks.
            cache._memory_cache[key] = (vector, 9999999999.0)
            return
            
        # Store with a long TTL (e.g., 30 days) since embeddings are immutable for the same model/text
        cache.set(key, vector, ttl=2592000)
