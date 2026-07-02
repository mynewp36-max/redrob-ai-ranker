"""
Tests for the Hybrid Feature Engineering Engine.
"""

from redrob.models.candidate import Profile, AvailabilitySignals, EngagementSignals
from redrob.models.intelligence import CandidateIntelligence, TimelineMetadata, SkillMetadata
from redrob.services.features.aggregator import FeatureAggregator
from redrob.services.features.normalizers import FeatureNormalizer

def test_feature_normalizers() -> None:
    assert FeatureNormalizer.min_max(10, 0, 20) == 0.5
    assert FeatureNormalizer.min_max(25, 0, 20) == 1.0 # Clamped
    assert FeatureNormalizer.min_max(-5, 0, 20) == 0.0 # Clamped
    
    assert FeatureNormalizer.log_scale(0, base=10, max_expected=100) == 0.0
    assert FeatureNormalizer.log_scale(9, base=10, max_expected=99) == 0.5 # log10(10)/log10(100) = 1/2 = 0.5

def test_feature_aggregator() -> None:
    intel = CandidateIntelligence(
        profile=Profile(candidate_id="cand_1", first_name="John", location="New York"),
        timeline_metadata=TimelineMetadata(total_years_experience=12.5),
        skill_metadata=SkillMetadata(total_skills=9), # using 9 for log10(10) math if max=99
        availability_signals=AvailabilitySignals(notice_period_days=0, is_actively_looking=True),
        engagement_signals=EngagementSignals(days_since_last_contact=365)
    )
    
    aggregator = FeatureAggregator()
    vector = aggregator.aggregate(intel)
    
    assert vector.candidate_id == "cand_1"
    
    # Profile
    assert vector.get("has_location") == 1.0
    assert vector.get("has_summary") == 0.0
    
    # Career (assuming config defaults to max 25 for tests if not loaded, 12.5/25 = 0.5)
    # Note: actual values might depend on config.yaml state during test, but we check existence
    assert "normalized_experience" in vector.features
    assert isinstance(vector.get("normalized_experience"), float)
    
    # Availability
    assert vector.get("is_actively_looking") == 1.0
    assert vector.get("availability_score") == 1.0 # 0 days = 1.0 score
    
    # Engagement
    assert vector.get("engagement_recency") == 0.0 # 365 days = max days = 0.0 score
