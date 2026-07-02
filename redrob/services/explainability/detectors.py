"""
Detects key strengths and gaps from the Evidence object.
"""

from typing import Tuple, Dict, Any
from redrob.models.explanation import Evidence

class StrengthDetector:
    """Isolates the most impactful positive traits."""
    
    def detect(self, evidence: Evidence) -> Dict[str, Any]:
        """Returns a dictionary of isolated strength variables."""
        strengths = {}
        
        if evidence.total_years_experience > 0:
            strengths["experience"] = evidence.total_years_experience
            
        if evidence.matched_mandatory_skills:
            # Pick top 3 for brevity
            strengths["top_skills"] = evidence.matched_mandatory_skills[:3]
            
        if evidence.is_actively_looking:
            strengths["active_seeker"] = True
            
        if evidence.strongest_matching_requirement:
            strengths["strongest_req"] = evidence.strongest_matching_requirement
            
        return strengths

class GapDetector:
    """Isolates the most impactful negative traits."""
    
    def detect(self, evidence: Evidence) -> Dict[str, Any]:
        """Returns a dictionary of isolated gap variables."""
        gaps = {}
        
        if evidence.missing_mandatory_skills:
            # Pick top 2 for brevity
            gaps["missing_skills"] = evidence.missing_mandatory_skills[:2]
            
        if evidence.has_career_gap:
            gaps["career_gap"] = True
            
        if evidence.total_years_experience == 0:
            gaps["no_experience"] = True
            
        if evidence.top_missing_requirement:
            gaps["top_missing_req"] = evidence.top_missing_requirement
            
        return gaps
