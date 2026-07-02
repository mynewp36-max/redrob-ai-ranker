"""
Tests for the Ranking and Decision Engine.
"""

from redrob.models.features import FeatureVector
from redrob.services.ranking.engine import RankingEngine

def test_ranking_engine_integration() -> None:
    # Setup mock feature vector
    fv = FeatureVector(
        candidate_id="cand_123",
        features={
            "normalized_experience": 1.0,
            "skill_density": 0.5,
            "has_career_gaps": 1.0, # Will trigger penalty
            "has_location": 0.0 # Will trigger confidence drop
        }
    )
    
    engine = RankingEngine()
    
    # We pass a semantic score of 0.8
    result = engine.rank(feature_vector=fv, semantic_score=0.8)
    
    assert result.candidate_id == "cand_123"
    assert result.baseline_score > 0.0
    
    # Penalties apply
    assert result.final_score < result.baseline_score
    assert any("career gap" in reason for reason in result.reasoning)
    
    # Confidence drops
    assert result.confidence_score < 1.0
    assert any("location" in reason for reason in result.reasoning)
    
    # Tie breaker check
    assert result.tie_breaker_key[2] == "cand_123"
    
def test_tie_breaker_sorting() -> None:
    engine = RankingEngine()
    
    fv1 = FeatureVector(candidate_id="A", features={"normalized_experience": 0.5})
    fv2 = FeatureVector(candidate_id="B", features={"normalized_experience": 0.5})
    fv3 = FeatureVector(candidate_id="C", features={"normalized_experience": 1.0})
    
    # Same score, diff experience
    key1 = engine.tie_breaker.generate_key(50.0, fv1)
    key3 = engine.tie_breaker.generate_key(50.0, fv3)
    
    # Same score, same experience, diff ID
    key2 = engine.tie_breaker.generate_key(50.0, fv2)
    
    # Sort keys: lower value comes first
    # key3 should win over key1 because experience is higher (-1.0 < -0.5)
    assert key3 < key1
    
    # key1 should win over key2 because ID "A" < "B"
    assert key1 < key2
