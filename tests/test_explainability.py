"""
Tests for the Explainability & Reasoning Engine.
"""

from redrob.models.candidate import Profile, SkillItem
from redrob.models.intelligence import CandidateIntelligence, TimelineMetadata
from redrob.models.jd import JDKnowledge, JDMetadata, Requirement, RequirementType
from redrob.models.ranking import RankingResult
from redrob.services.explainability.generator import ReasonGenerator

def test_explainability_generation() -> None:
    # 1. Mock Candidate
    cand = CandidateIntelligence(
        profile=Profile(candidate_id="cand_exp_1", first_name="Alice"),
        skills=[SkillItem(name="Python"), SkillItem(name="AWS")],
        timeline_metadata=TimelineMetadata(total_years_experience=5.5)
    )
    
    # 2. Mock JD
    jd = JDKnowledge(
        metadata=JDMetadata(role_title="Backend Engineer"),
        requirements=[
            Requirement(description="Need Python", req_type=RequirementType.MANDATORY, extracted_skills=["Python"]),
            Requirement(description="Need SQL", req_type=RequirementType.MANDATORY, extracted_skills=["SQL"]),
            Requirement(description="Prefer AWS", req_type=RequirementType.PREFERRED, extracted_skills=["AWS"])
        ]
    )
    
    # 3. Mock Ranking Result
    ranking = RankingResult(
        candidate_id="cand_exp_1",
        baseline_score=80.0,
        final_score=75.0,
        confidence_score=0.9,
        is_qualified=True,
        reasoning=[],
        tie_breaker_key=(-75.0, -5.5, "cand_exp_1")
    )
    
    generator = ReasonGenerator()
    result = generator.generate(cand, jd, ranking)
    
    # Verify Evidence Map
    assert result.evidence.total_years_experience == 5.5
    assert "Python" in result.evidence.matched_mandatory_skills
    assert "SQL" in result.evidence.missing_mandatory_skills
    assert "AWS" in result.evidence.matched_preferred_skills
    
    # Verify Output Strings (No Hallucination)
    assert result.strengths_explanation is not None
    assert "5.5" in result.strengths_explanation
    assert "Python" in result.strengths_explanation
    
    assert result.gaps_explanation is not None
    assert "SQL" in result.gaps_explanation
