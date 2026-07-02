"""
Extracts raw facts into an Evidence object.
"""

from typing import List, Optional
from redrob.models.intelligence import CandidateIntelligence
from redrob.models.ranking import RankingResult
from redrob.models.explanation import Evidence

class EvidenceExtractor:
    """Collects purely factual data points to form a baseline for reasoning."""
    
    def extract(
        self, 
        candidate: CandidateIntelligence, 
        ranking_result: RankingResult,
        matched_mandatory: List[str],
        matched_preferred: List[str],
        missing_mandatory: List[str],
        strongest_match: Optional[str] = None,
        top_missing: Optional[str] = None
    ) -> Evidence:
        """
        Builds the Evidence object from raw structures.
        """
        timeline = candidate.timeline_metadata
        avail = candidate.availability_signals
        
        return Evidence(
            candidate_id=candidate.profile.candidate_id,
            total_years_experience=timeline.total_years_experience,
            matched_mandatory_skills=matched_mandatory,
            matched_preferred_skills=matched_preferred,
            missing_mandatory_skills=missing_mandatory,
            has_career_gap=timeline.has_gaps,
            is_actively_looking=avail.is_actively_looking,
            raw_score=ranking_result.final_score,
            strongest_matching_requirement=strongest_match,
            top_missing_requirement=top_missing
        )
