"""
Deterministic tie-breaking logic.
"""

from typing import Tuple
from redrob.models.features import FeatureVector

class TieBreaker:
    """Generates a sorting key to guarantee deterministic ranking."""
    
    def generate_key(self, final_score: float, feature_vector: FeatureVector) -> Tuple[float, float, str]:
        """
        Creates a sort key: (final_score, normalized_experience, candidate_id)
        Used for descending sort, but IDs are string so usually sorted ascending.
        We'll keep the tuple simple: downstream systems sort by [0] desc, [1] desc, [2] asc.
        """
        # We negate the numerical values so a simple ascending sort on the tuple works perfectly.
        # e.g., sorted(results, key=lambda x: x.tie_breaker_key)
        score_component = -final_score
        experience_component = -feature_vector.get("normalized_experience", 0.0)
        id_component = feature_vector.candidate_id
        
        return (score_component, experience_component, id_component)
