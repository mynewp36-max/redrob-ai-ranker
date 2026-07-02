"""
Domain models for explanations and verifiable facts.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class Evidence(BaseModel):
    """
    A collection of verifiable facts about a candidate, drawn directly from data structures.
    No LLM generation or hallucination permitted here.
    """
    candidate_id: str
    total_years_experience: float = 0.0
    matched_mandatory_skills: List[str] = Field(default_factory=list)
    matched_preferred_skills: List[str] = Field(default_factory=list)
    missing_mandatory_skills: List[str] = Field(default_factory=list)
    has_career_gap: bool = False
    is_actively_looking: bool = False
    raw_score: float = 0.0
    strongest_matching_requirement: Optional[str] = None
    top_missing_requirement: Optional[str] = None

class ExplanationResult(BaseModel):
    """
    The final human-readable explanation, categorized and backed by raw evidence.
    """
    candidate_id: str
    strengths_explanation: str = Field(..., description="1-2 sentences highlighting top strengths.")
    gaps_explanation: Optional[str] = Field(None, description="1-2 sentences highlighting key gaps or penalties.")
    evidence: Evidence = Field(..., description="The raw facts used to generate these sentences.")
