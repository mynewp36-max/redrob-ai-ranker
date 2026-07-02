"""
Typed domain models for Job Description entities and JDKnowledge.
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class RequirementType(str, Enum):
    """Classification of a requirement's strictness."""
    MANDATORY = "MANDATORY"
    PREFERRED = "PREFERRED"
    OPTIONAL = "OPTIONAL"
    BONUS = "BONUS"
    CONSTRAINT = "CONSTRAINT"

class Requirement(BaseModel):
    """A single classified requirement extracted from the JD."""
    description: str = Field(..., description="The original requirement text")
    req_type: RequirementType = Field(default=RequirementType.MANDATORY, description="Classified strictness")
    extracted_skills: List[str] = Field(default_factory=list, description="Skills detected in this requirement")

class JDMetadata(BaseModel):
    """Structured metadata about the role itself."""
    role_title: str = Field(..., description="Title of the role")
    min_experience_years: Optional[float] = Field(None, description="Minimum years of experience required")
    max_experience_years: Optional[float] = Field(None, description="Maximum years of experience requested")
    work_mode: Optional[str] = Field(None, description="e.g., Remote, Hybrid, On-site")
    location: Optional[str] = Field(None, description="Geographic location if applicable")

class JDKnowledge(BaseModel):
    """
    The ultimate enriched object representing the recruiter's knowledge
    of what the job entails.
    """
    metadata: JDMetadata
    responsibilities: List[str] = Field(default_factory=list, description="List of day-to-day responsibilities")
    requirements: List[Requirement] = Field(default_factory=list, description="List of classified requirements")
    
    @property
    def mandatory_requirements(self) -> List[Requirement]:
        return [r for r in self.requirements if r.req_type == RequirementType.MANDATORY]
        
    @property
    def preferred_requirements(self) -> List[Requirement]:
        return [r for r in self.requirements if r.req_type in (RequirementType.PREFERRED, RequirementType.BONUS)]
        
    @property
    def all_extracted_skills(self) -> List[str]:
        """Aggregate list of all skills extracted across all requirements."""
        skills = set()
        for req in self.requirements:
            skills.update(req.extracted_skills)
        return sorted(list(skills))
