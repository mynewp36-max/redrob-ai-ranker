"""
Feature builder that orchestrates parsers and analyzers to create CandidateIntelligence objects.
"""

from typing import Dict, Any

from redrob.core.logger import logger
from redrob.models.intelligence import CandidateIntelligence
from redrob.services.intelligence.parsers import (
    ProfileParser,
    CareerParser,
    EducationParser,
    SkillParser,
    CertificationParser,
    LanguageParser,
    BehavioralSignalParser,
    AvailabilitySignalParser,
    ReliabilitySignalParser,
    EngagementSignalParser
)
from redrob.services.intelligence.analyzers import (
    TimelineAnalyzer,
    SkillAnalyzer
)
from redrob.utils.timer import timer

class FeatureBuilder:
    """
    Orchestrates the conversion of a raw candidate dictionary into a 
    fully enriched CandidateIntelligence object.
    Designed for streaming compatibility (processes one candidate at a time).
    """
    def __init__(self) -> None:
        self.profile_parser = ProfileParser()
        self.career_parser = CareerParser()
        self.edu_parser = EducationParser()
        self.skill_parser = SkillParser()
        self.cert_parser = CertificationParser()
        self.lang_parser = LanguageParser()
        self.behavioral_parser = BehavioralSignalParser()
        self.availability_parser = AvailabilitySignalParser()
        self.reliability_parser = ReliabilitySignalParser()
        self.engagement_parser = EngagementSignalParser()
        
        self.timeline_analyzer = TimelineAnalyzer()
        self.skill_analyzer = SkillAnalyzer()

    @timer("FeatureBuilder.build")
    def build(self, raw_candidate: Dict[str, Any]) -> CandidateIntelligence:
        """
        Builds a CandidateIntelligence object from raw JSON data.
        Fails softly on individual sub-sections to maximize data extraction.
        
        Args:
            raw_candidate: Dictionary representing a raw candidate.
            
        Returns:
            A populated CandidateIntelligence object.
        """
        cand_id = raw_candidate.get("id") or raw_candidate.get("candidate_id") or "UNKNOWN"
        logger.debug(f"Building intelligence for candidate: {cand_id}")
        
        # 1. Parsing Phase
        profile = self.profile_parser.parse(raw_candidate)
        career = self.career_parser.parse(raw_candidate.get("career_history", []))
        education = self.edu_parser.parse(raw_candidate.get("education", []))
        skills = self.skill_parser.parse(raw_candidate.get("skills", []))
        certs = self.cert_parser.parse(raw_candidate.get("certifications", []))
        langs = self.lang_parser.parse(raw_candidate.get("languages", []))
        behaviors = self.behavioral_parser.parse(raw_candidate.get("behavioral_signals", {}))
        avail_signals = self.availability_parser.parse(raw_candidate)
        rel_signals = self.reliability_parser.parse(raw_candidate)
        eng_signals = self.engagement_parser.parse(raw_candidate)
        
        # 2. Analysis Phase
        timeline_meta = self.timeline_analyzer.analyze(career)
        skill_meta = self.skill_analyzer.analyze(skills)
        
        # 3. Final Assembly
        return CandidateIntelligence(
            profile=profile,
            career_history=career,
            education=education,
            skills=skills,
            certifications=certs,
            languages=langs,
            behavioral_signals=behaviors,
            availability_signals=avail_signals,
            reliability_signals=rel_signals,
            engagement_signals=eng_signals,
            timeline_metadata=timeline_meta,
            skill_metadata=skill_meta
        )
