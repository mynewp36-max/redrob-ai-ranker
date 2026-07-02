"""
Score aggregation logic using weighted sums from configuration.
"""

from typing import Dict, Any

from redrob.models.features import FeatureVector
from redrob.config.manager import config

class ScoreAggregator:
    """Computes a baseline score (0-100) by applying configured weights to the feature vector."""
    
    def __init__(self) -> None:
        # Load weights from config, defaulting to an empty dict if not found
        self.weights: Dict[str, float] = config.get("weights", {})
        self.feature_weight = float(config.get("feature_weight", 1.0))
        self.semantic_weight = float(config.get("semantic_weight", 0.0))

    def aggregate(self, feature_vector: FeatureVector, semantic_score: float = 0.0) -> float:
        """
        Calculates the weighted sum of features, scaled to 100, 
        and blends it with the semantic similarity score.
        """
        raw_feature_score = 0.0
        total_weight = sum(self.weights.values())
        
        if total_weight > 0:
            for feature_name, feature_value in feature_vector.features.items():
                weight = self.weights.get(feature_name, 0.0)
                raw_feature_score += feature_value * weight
                
            # Normalize feature score to a 0-100 scale based on the total possible weight
            normalized_feature_score = (raw_feature_score / total_weight) * 100.0
        else:
            normalized_feature_score = 0.0
            
        # Semantic score is assumed to be -1.0 to 1.0 (cosine). Scale it to 0-100.
        normalized_semantic_score = max(0.0, (semantic_score + 1.0) / 2.0) * 100.0
        
        # Blend features and semantics
        final_baseline = (normalized_feature_score * self.feature_weight) + (normalized_semantic_score * self.semantic_weight)
        
        return round(final_baseline, 2)
