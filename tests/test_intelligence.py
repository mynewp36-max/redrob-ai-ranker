"""
Tests for the Candidate Intelligence Engine.
"""

from redrob.services.intelligence.builder import FeatureBuilder
from redrob.models.intelligence import CandidateIntelligence

def test_feature_builder_empty() -> None:
    builder = FeatureBuilder()
    raw: dict = {}
    
    intel = builder.build(raw)
    
    assert isinstance(intel, CandidateIntelligence)
    assert intel.profile.candidate_id == "UNKNOWN"
    assert intel.timeline_metadata.total_years_experience == 0.0

def test_feature_builder_valid_data() -> None:
    builder = FeatureBuilder()
    raw = {
        "id": "cand_123",
        "career_history": [
            {
                "company_name": "Tech Corp",
                "title": "Engineer",
                "start_date": "2020-01-01",
                "end_date": "2022-01-01"
            }
        ],
        "skills": [
            {"name": "Python", "years_experience": 5, "has_assessment": True}
        ],
        "behavioral_signals": {
            "leadership": 0.8,
            "teamwork": 1.5 # Should normalize to 1.0
        }
    }
    
    intel = builder.build(raw)
    
    assert intel.profile.candidate_id == "cand_123"
    assert intel.timeline_metadata.total_years_experience == 2.0
    assert intel.skill_metadata.total_skills == 1
    assert intel.skill_metadata.assessed_skills_count == 1
    assert intel.behavioral_signals.leadership == 0.8
    assert intel.behavioral_signals.teamwork == 1.0
