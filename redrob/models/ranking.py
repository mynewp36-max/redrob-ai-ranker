"""
Domain models for the Ranking and Decision Engine.
"""

from typing import List, Tuple
from pydantic import BaseModel, Field

class RankingResult(BaseModel):
    """
    The final output of the Decision Engine for a single candidate.
    """
    candidate_id: str
    
    # Core Scores
    baseline_score: float = Field(..., description="Raw weighted score before modifiers.")
    final_score: float = Field(..., description="Ultimate score after all penalties and bonuses.")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Reliability of the score based on data completeness.")
    
    # Decisions
    is_qualified: bool = Field(..., description="Whether the candidate meets hard constraints and minimum thresholds.")
    
    # Explanations
    reasoning: List[str] = Field(default_factory=list, description="Human-readable explanations for applied rules/modifiers.")
    
    # Deterministic Tie Breaker (Score, Experience, Alpha ID)
    tie_breaker_key: Tuple[float, float, str] = Field(
        ..., 
        description="Tuple used for absolute deterministic sorting across identical final scores."
    )
