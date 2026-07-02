"""
Cosine similarity utilities utilizing pure Python math for CPU efficiency.
"""

import math
from typing import List

from redrob.core.logger import logger

def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Calculates the cosine similarity between two dense vectors.
    Uses standard math library to avoid heavy numpy dependencies for single operations.
    
    Args:
        vec1: First vector.
        vec2: Second vector.
        
    Returns:
        Float between -1.0 and 1.0. Returns 0.0 if either vector is zero-magnitude.
    """
    if len(vec1) != len(vec2):
        logger.error(f"Vector dimension mismatch: {len(vec1)} vs {len(vec2)}")
        return 0.0
        
    dot_product = 0.0
    norm1_sq = 0.0
    norm2_sq = 0.0
    
    for v1, v2 in zip(vec1, vec2):
        dot_product += v1 * v2
        norm1_sq += v1 * v1
        norm2_sq += v2 * v2
        
    if norm1_sq == 0.0 or norm2_sq == 0.0:
        return 0.0
        
    return dot_product / (math.sqrt(norm1_sq) * math.sqrt(norm2_sq))
