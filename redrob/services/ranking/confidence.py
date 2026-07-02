"""
Estimates the reliability of the score based on data completeness.
"""

from typing import List, Tuple
from redrob.models.features import FeatureVector
from redrob.config.manager import config

class ConfidenceEstimator:
    """Calculates a confidence score [0.0, 1.0]."""
    
    def estimate(self, feature_vector: FeatureVector) -> Tuple[float, List[str]]:
        reasoning = []
        confidence = 1.0
        
        # Heuristics for data absence
        if feature_vector.get("has_location") < 0.5:
            confidence -= 0.1
            reasoning.append("Reduced confidence: Missing location data.")
            
        if feature_vector.get("skill_density") == 0.0:
            confidence -= 0.2
            reasoning.append("Reduced confidence: No skills detected.")
            
        if feature_vector.get("normalized_experience") == 0.0:
            confidence -= 0.2
            reasoning.append("Reduced confidence: No career history detected.")
            
        final_confidence = max(0.0, min(1.0, confidence))
        return final_confidence, reasoning
