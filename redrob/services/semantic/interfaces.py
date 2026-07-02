"""
Interfaces for the Semantic Engine.
"""

from abc import ABC, abstractmethod
from typing import List

class IEmbeddingProvider(ABC):
    """
    Abstract Base Class defining the contract for any Embedding Provider.
    """
    
    @abstractmethod
    def embed(self, text: str) -> List[float]:
        """
        Converts a string of text into a dense vector embedding.
        
        Args:
            text: The input text.
            
        Returns:
            A list of floats representing the embedding.
        """
        pass
