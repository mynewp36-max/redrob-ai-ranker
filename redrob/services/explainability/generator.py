"""
The Orchestrator for the Explainability Engine.
"""

from redrob.core.logger import logger
from redrob.models.intelligence import CandidateIntelligence
from redrob.models.jd import JDKnowledge
from redrob.models.ranking import RankingResult
from redrob.models.explanation import ExplanationResult

from redrob.services.explainability.evidence import EvidenceExtractor
from redrob.services.explainability.mapper import JDMapper
from redrob.services.explainability.detectors import StrengthDetector, GapDetector
from redrob.services.explainability.variation import VariationEngine
from redrob.services.explainability.validator import HallucinationValidator

class ReasonGenerator:
    """Combines evidence extraction, detection, and generation to produce safe explanations."""
    
    def __init__(self) -> None:
        self.extractor = EvidenceExtractor()
        self.mapper = JDMapper()
        self.strength_detector = StrengthDetector()
        self.gap_detector = GapDetector()
        self.variation_engine = VariationEngine()
        self.validator = HallucinationValidator()

    def generate(
        self, 
        candidate: CandidateIntelligence, 
        jd: JDKnowledge, 
        ranking: RankingResult
    ) -> ExplanationResult:
        """
        Main entry point to generate the 1-2 sentence explanation.
        """
        cand_id = candidate.profile.candidate_id
        
        # 1. Map JD vs Candidate
        matched_man, matched_pref, missing_man, strongest_req, top_missing_req = self.mapper.map_skills(candidate, jd)
        
        # 2. Extract Evidence
        evidence = self.extractor.extract(
            candidate, ranking, matched_man, matched_pref, missing_man, strongest_req, top_missing_req
        )
        
        # 3. Detect Top Strengths and Gaps
        strengths = self.strength_detector.detect(evidence)
        gaps = self.gap_detector.detect(evidence)
        
        # 4. Generate Variations
        strength_str = self.variation_engine.generate_strength_sentence(cand_id, strengths)
        gap_str = self.variation_engine.generate_gap_sentence(cand_id, gaps) if gaps else None
        
        # 5. Validate (Strict Anti-Hallucination Guardrail)
        if not self.validator.validate(strength_str, strengths):
            logger.error(f"Hallucination detected in strength string for {cand_id}. Falling back.")
            strength_str = "Candidate meets baseline qualifications based on extracted data."
            
        if gap_str and not self.validator.validate(gap_str, gaps):
            logger.error(f"Hallucination detected in gap string for {cand_id}. Falling back.")
            gap_str = None
            
        return ExplanationResult(
            candidate_id=cand_id,
            strengths_explanation=strength_str,
            gaps_explanation=gap_str,
            evidence=evidence
        )
