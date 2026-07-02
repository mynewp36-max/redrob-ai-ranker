"""
Embedding providers and factory pattern implementation.
"""

import hashlib
import random
from typing import List, Dict, Type

from redrob.core.logger import logger
from redrob.config.manager import config
from redrob.services.semantic.interfaces import IEmbeddingProvider
from redrob.services.semantic.cache import EmbeddingCache

class DummyEmbeddingProvider(IEmbeddingProvider):
    """
    A CPU-friendly dummy provider for testing and development.
    Generates deterministic vectors based on the text hash so that 
    identical texts always produce identical vectors, and similar texts 
    produce somewhat arbitrary but consistent vectors.
    """
    def __init__(self, vector_size: int = 1536) -> None:
        self.vector_size = vector_size
        self.cache = EmbeddingCache("DummyEmbeddingProvider")
        
        # Pre-generate 1000 deterministic L2-normalized pseudo-random vectors
        self.pool = []
        rng = random.Random(42) # constant seed for pool generation
        for _ in range(1000):
            vector = [rng.uniform(-1.0, 1.0) for _ in range(self.vector_size)]
            norm = sum(x**2 for x in vector) ** 0.5
            if norm > 0:
                vector = [x / norm for x in vector]
            self.pool.append(vector)

    def embed(self, text: str) -> List[float]:
        # Check cache first
        cached = self.cache.get(text)
        if cached:
            return cached

        # Fast deterministic pool selection based on text hash seed
        seed = int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16)
        vector = self.pool[seed % len(self.pool)]
            
        self.cache.set(text, vector)
        return vector

class ProviderFactory:
    """
    Factory for instantiating embedding providers based on configuration.
    """
    _providers: Dict[str, Type[IEmbeddingProvider]] = {
        "dummy": DummyEmbeddingProvider
        # Add real providers here (e.g., "openai": OpenAIEmbeddingProvider)
    }

    @classmethod
    def create(cls) -> IEmbeddingProvider:
        """
        Creates and returns the configured embedding provider.
        """
        provider_name = config.get("semantic.provider", "dummy").lower()
        provider_class = cls._providers.get(provider_name)
        
        if not provider_class:
            logger.warning(f"Embedding provider '{provider_name}' not found. Falling back to dummy.")
            provider_class = DummyEmbeddingProvider
            
        return provider_class()
