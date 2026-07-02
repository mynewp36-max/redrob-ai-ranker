"""
Evaluates hard constraints to determine if a candidate is qualified.
"""

from typing import List, Tuple
from redrob.models.features import FeatureVector
from redrob.models.jd import JDKnowledge
from redrob.config.manager import config

class RuleEvaluator:
    """Determines absolute qualification based on JD constraints and minimum thresholds."""
    
    def __init__(self) -> None:
        self.min_score = float(config.get("thresholds.minimum_score_to_qualify", 0.0))

    def evaluate(self, final_score: float, feature_vector: FeatureVector, jd: JDKnowledge = None) -> Tuple[bool, List[str]]:
        """
        Returns True if qualified, False otherwise, along with reasoning.
        """
        reasoning = []
        is_qualified = True
        
        # 1. Score threshold check
        if final_score < self.min_score:
            is_qualified = False
            reasoning.append(f"Disqualified: Final score {final_score:.2f} is below minimum threshold {self.min_score}.")
            
        # 2. Hard JD Constraints check
        if jd:
            # Basic validation: ensure candidate has at least some score if jd expects strict things
            if not feature_vector.get("has_location") and jd.metadata.location:
                # Optionally disqualify based on strict rules, but for now we'll just log
                reasoning.append("Warning: Candidate location may not match JD location.")
            
        if is_qualified:
            reasoning.append("Candidate meets all minimum qualification rules.")
            
        return is_qualified, reasoning
