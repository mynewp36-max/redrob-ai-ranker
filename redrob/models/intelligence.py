"""
Models representing the engineered intelligence features and final object.
"""

from typing import List, Optional
from pydantic import BaseModel, Field
from redrob.models.candidate import (
    Profile,
    CareerHistoryItem,
    EducationItem,
    SkillItem,
    CertificationItem,
    LanguageItem,
    BehavioralSignals,
    AvailabilitySignals,
    ReliabilitySignals,
    EngagementSignals,
)

class TimelineMetadata(BaseModel):
    """Engineered features based on career history."""
    total_years_experience: float = 0.0
    average_tenure_years: float = 0.0
    longest_tenure_years: float = 0.0
    number_of_roles: int = 0
    number_of_companies: int = 0
    has_gaps: bool = False
    is_currently_employed: bool = False

class SkillMetadata(BaseModel):
    """Engineered features based on skills."""
    total_skills: int = 0
    assessed_skills_count: int = 0
    top_categories: List[str] = Field(default_factory=list)

class CandidateIntelligence(BaseModel):
    """
    The ultimate enriched candidate object ready for ranking and semantic matching.
    Contains both the normalized raw data and the engineered intelligence features.
    """
    # Normalized Raw Data
    profile: Profile
    career_history: List[CareerHistoryItem] = Field(default_factory=list)
    education: List[EducationItem] = Field(default_factory=list)
    skills: List[SkillItem] = Field(default_factory=list)
    certifications: List[CertificationItem] = Field(default_factory=list)
    languages: List[LanguageItem] = Field(default_factory=list)
    behavioral_signals: BehavioralSignals = Field(default_factory=BehavioralSignals)
    availability_signals: AvailabilitySignals = Field(default_factory=AvailabilitySignals)
    reliability_signals: ReliabilitySignals = Field(default_factory=ReliabilitySignals)
    engagement_signals: EngagementSignals = Field(default_factory=EngagementSignals)

    # Engineered Features
    timeline_metadata: TimelineMetadata = Field(default_factory=TimelineMetadata)
    skill_metadata: SkillMetadata = Field(default_factory=SkillMetadata)
