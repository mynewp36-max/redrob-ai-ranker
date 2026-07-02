"""
Modular feature builders for specific candidate attributes.
"""

from abc import ABC, abstractmethod
from typing import Dict

from redrob.models.intelligence import CandidateIntelligence
from redrob.services.features.normalizers import ConfiguredNormalizer

class IFeatureBuilder(ABC):
    """Interface for all feature builders."""
    @abstractmethod
    def build(self, candidate: CandidateIntelligence) -> Dict[str, float]:
        """Extracts and normalizes features into a dictionary of floats."""
        pass

class ProfileFeatureBuilder(IFeatureBuilder):
    def build(self, candidate: CandidateIntelligence) -> Dict[str, float]:
        profile = candidate.profile
        # Just simple presence checks as boolean proxies
        return {
            "has_location": 1.0 if profile.location else 0.0,
            "has_summary": 1.0 if profile.summary else 0.0,  # Informational only: profile completeness indicator
        }

class CareerFeatureBuilder(IFeatureBuilder):
    def build(self, candidate: CandidateIntelligence) -> Dict[str, float]:
        timeline = candidate.timeline_metadata
        return {
            "normalized_experience": ConfiguredNormalizer.normalize_experience(timeline.total_years_experience),
            "normalized_tenure": ConfiguredNormalizer.normalize_experience(timeline.average_tenure_years),
            "is_employed": 1.0 if timeline.is_currently_employed else 0.0,  # Informational only: current employment status
            "has_career_gaps": 1.0 if timeline.has_gaps else 0.0,
        }

class SkillsFeatureBuilder(IFeatureBuilder):
    def build(self, candidate: CandidateIntelligence) -> Dict[str, float]:
        meta = candidate.skill_metadata
        total_normalized = ConfiguredNormalizer.normalize_skill_count(meta.total_skills)
        assessed_ratio = (meta.assessed_skills_count / meta.total_skills) if meta.total_skills > 0 else 0.0
        
        return {
            "skill_density": total_normalized,
            "skill_assessment_ratio": assessed_ratio
        }

class EducationFeatureBuilder(IFeatureBuilder):
    def build(self, candidate: CandidateIntelligence) -> Dict[str, float]:
        has_edu = len(candidate.education) > 0
        return {
            "has_education": 1.0 if has_edu else 0.0
        }

class BehavioralSignalBuilder(IFeatureBuilder):
    def build(self, candidate: CandidateIntelligence) -> Dict[str, float]:
        beh = candidate.behavioral_signals
        return {
            "behavior_leadership": beh.leadership,
            "behavior_teamwork": beh.teamwork,
            "behavior_communication": beh.communication,
            "behavior_problem_solving": beh.problem_solving,
            "behavior_adaptability": beh.adaptability,
        }

class AvailabilityReliabilityBuilder(IFeatureBuilder):
    def build(self, candidate: CandidateIntelligence) -> Dict[str, float]:
        avail = candidate.availability_signals
        rel = candidate.reliability_signals
        
        # Notice period: closer to 0 days is better (1.0). Max 90 days.
        notice_score = ConfiguredNormalizer.normalize_days(avail.notice_period_days, max_days=90) if avail.notice_period_days is not None else 0.5
        
        return {
            "is_actively_looking": 1.0 if avail.is_actively_looking else 0.0,
            "availability_score": notice_score,
            "interview_attendance_rate": rel.interview_attendance_rate if rel.interview_attendance_rate is not None else 0.5,
            "offer_acceptance_rate": rel.offer_acceptance_rate if rel.offer_acceptance_rate is not None else 0.5,  # Informational only: historical acceptance rate
        }

class RecruiterEngagementBuilder(IFeatureBuilder):
    def build(self, candidate: CandidateIntelligence) -> Dict[str, float]:
        eng = candidate.engagement_signals
        
        # Recency score: closer to 0 days since last contact is better (1.0). Max 365 days.
        recency_score = ConfiguredNormalizer.normalize_days(eng.days_since_last_contact, max_days=365) if eng.days_since_last_contact is not None else 0.0
        
        return {
            "response_rate": eng.response_rate if eng.response_rate is not None else 0.5,  # Informational only: candidate response rate
            "engagement_recency": recency_score
        }
