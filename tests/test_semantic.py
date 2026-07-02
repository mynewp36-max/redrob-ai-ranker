"""
Tests for the Semantic Intelligence Engine.
"""

from redrob.services.semantic.providers import ProviderFactory, DummyEmbeddingProvider
from redrob.services.semantic.similarity import cosine_similarity
from redrob.services.semantic.builders import CandidateDocumentBuilder
from redrob.models.candidate import Profile, SkillItem
from redrob.models.intelligence import CandidateIntelligence, SkillMetadata

def test_dummy_provider_determinism() -> None:
    provider = ProviderFactory.create()
    assert isinstance(provider, DummyEmbeddingProvider)
    
    text = "Machine Learning Engineer"
    vec1 = provider.embed(text)
    vec2 = provider.embed(text)
    
    # Must be deterministic
    assert vec1 == vec2
    
def test_cosine_similarity() -> None:
    vec1 = [1.0, 0.0, 0.0]
    vec2 = [1.0, 0.0, 0.0]
    vec3 = [0.0, 1.0, 0.0]
    
    assert cosine_similarity(vec1, vec2) == 1.0
    assert cosine_similarity(vec1, vec3) == 0.0
    
def test_candidate_document_builder() -> None:
    intel = CandidateIntelligence(
        profile=Profile(candidate_id="cand_1", first_name="John", last_name="Doe"),
        skills=[SkillItem(name="Python"), SkillItem(name="SQL")],
        skill_metadata=SkillMetadata(total_skills=2)
    )
    
    builder = CandidateDocumentBuilder()
    doc = builder.build_skills_document(intel)
    
    assert doc.id == "cand_1"
    assert doc.doc_type == "CANDIDATE_SKILLS"
    assert "Python" in doc.text
    assert "SQL" in doc.text
    assert doc.metadata["total_skills"] == 2
