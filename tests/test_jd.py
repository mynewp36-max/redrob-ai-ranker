"""
Tests for the JD Intelligence Engine.
"""

from redrob.services.jd.builder import JDKnowledgeBuilder
from redrob.models.jd import RequirementType

def test_jd_builder_basic() -> None:
    builder = JDKnowledgeBuilder()
    
    # Mocking taxonomy matching by passing known exact strings
    raw_jd = {
        "title": "Senior Python Engineer",
        "min_experience_years": 5.0,
        "work_mode": "Hybrid",
        "requirements": [
            "Must have strong experience with Python and SQL",
            "Experience with AWS is preferred",
            "Nice to have: Docker and Kubernetes",
            "Must be located in New York"
        ],
        "responsibilities": [
            "Write clean code",
            "Mentor juniors"
        ]
    }
    
    knowledge = builder.build(raw_jd)
    
    assert knowledge.metadata.role_title == "Senior Python Engineer"
    assert knowledge.metadata.min_experience_years == 5.0
    assert knowledge.metadata.work_mode == "Hybrid"
    
    assert len(knowledge.responsibilities) == 2
    assert len(knowledge.requirements) == 4
    
    # Verify classification based on heuristics
    req_types = [r.req_type for r in knowledge.requirements]
    assert req_types[0] == RequirementType.MANDATORY
    assert req_types[1] == RequirementType.PREFERRED
    assert req_types[2] == RequirementType.BONUS
    assert req_types[3] == RequirementType.CONSTRAINT
    
    # Check if taxonomy extractor found keywords (assuming taxonomy loaded from config)
    # The taxonomy config has Python, SQL, AWS, Docker, Kubernetes.
    all_skills = knowledge.all_extracted_skills
    assert "Python" in all_skills
    assert "SQL" in all_skills
    assert "AWS" in all_skills
    
    # Verify properties
    assert len(knowledge.mandatory_requirements) == 1
    assert len(knowledge.preferred_requirements) == 2 # PREFERRED + BONUS
