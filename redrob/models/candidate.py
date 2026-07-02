"""
Strongly typed domain models for raw candidate data using Pydantic.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import date

class Profile(BaseModel):
    """Core biographical information."""
    candidate_id: str = Field(..., description="Unique candidate identifier")
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None

class CareerHistoryItem(BaseModel):
    """A single job entry."""
    company_name: str
    title: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: bool = False
    description: Optional[str] = None

class EducationItem(BaseModel):
    """A single educational degree or diploma."""
    institution: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None

class SkillItem(BaseModel):
    """A specific skill and its context."""
    name: str
    years_experience: Optional[float] = None
    proficiency_level: Optional[str] = None
    has_assessment: bool = False

class CertificationItem(BaseModel):
    """A professional certification."""
    name: str
    issuer: Optional[str] = None
    date_issued: Optional[date] = None
    is_valid: bool = True

class LanguageItem(BaseModel):
    """Language fluency information."""
    language: str
    proficiency: str

class BehavioralSignals(BaseModel):
    """Normalized behavioral signals provided by the dataset."""
    leadership: float = Field(0.0, ge=0.0, le=1.0)
    teamwork: float = Field(0.0, ge=0.0, le=1.0)
    communication: float = Field(0.0, ge=0.0, le=1.0)
    problem_solving: float = Field(0.0, ge=0.0, le=1.0)
    adaptability: float = Field(0.0, ge=0.0, le=1.0)
    custom_signals: Dict[str, float] = Field(default_factory=dict)

class AvailabilitySignals(BaseModel):
    """Metrics related to candidate availability."""
    notice_period_days: Optional[int] = None
    is_actively_looking: bool = False

class ReliabilitySignals(BaseModel):
    """Metrics related to candidate reliability."""
    interview_attendance_rate: Optional[float] = Field(None, ge=-1.0, le=1.0)
    offer_acceptance_rate: Optional[float] = Field(None, ge=-1.0, le=1.0)

class EngagementSignals(BaseModel):
    """Metrics related to recruiter engagement."""
    response_rate: Optional[float] = Field(None, ge=-1.0, le=1.0)
    days_since_last_contact: Optional[int] = None
