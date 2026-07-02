"""
Applies configured penalties and bonuses to the baseline score.
"""

from typing import List, Tuple
from redrob.models.features import FeatureVector
from redrob.config.manager import config

class ModifierEngine:
    """Evaluates candidate features to apply score modifiers (penalties/bonuses)."""
    
    def __init__(self) -> None:
        self.penalties = config.get("penalties", {})
        self.bonuses = config.get("bonuses", {})

    def evaluate(self, feature_vector: FeatureVector) -> Tuple[float, List[str]]:
        """
        Returns the net score modifier and a list of reasoning strings.
        """
        net_modifier = 0.0
        reasoning = []
        
        # Example Penalty: Career Gap
        if feature_vector.get("has_career_gaps") > 0.5:
            gap_penalty = float(self.penalties.get("career_gap", 0.0))
            if gap_penalty < 0:
                net_modifier += gap_penalty
                reasoning.append(f"Applied penalty for career gap ({gap_penalty}).")
                
        # Example Penalty: Low Attendance
        if feature_vector.get("interview_attendance_rate") < 0.5:
            att_penalty = float(self.penalties.get("low_attendance", 0.0))
            if att_penalty < 0:
                net_modifier += att_penalty
                reasoning.append(f"Applied penalty for low historical attendance ({att_penalty}).")
                
        # Example Bonus: Active Job Seeker
        if feature_vector.get("is_actively_looking") > 0.5:
            seeker_bonus = float(self.bonuses.get("active_job_seeker", 0.0))
            if seeker_bonus > 0:
                net_modifier += seeker_bonus
                reasoning.append(f"Applied bonus for being actively looking ({seeker_bonus}).")

        # Example Bonus: Top Tier Education
        if feature_vector.get("has_education") > 0.5:
             edu_bonus = float(self.bonuses.get("top_tier_education", 0.0))
             if edu_bonus > 0:
                 net_modifier += edu_bonus
                 reasoning.append(f"Applied bonus for recognized education ({edu_bonus}).")

        return net_modifier, reasoning
