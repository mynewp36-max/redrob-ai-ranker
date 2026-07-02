"""
Document Builders.
Converts structured Intelligence objects into semantic text representations.
"""

from typing import List

from redrob.models.semantic import SemanticDocument
from redrob.models.jd import JDKnowledge
from redrob.models.intelligence import CandidateIntelligence

class JDDocumentBuilder:
    """Creates SemanticDocuments from a JDKnowledge object."""
    
    def build_role_document(self, jd_id: str, jd: JDKnowledge) -> SemanticDocument:
        """Builds a semantic representation of the role's responsibilities and core identity."""
        lines = [f"Role: {jd.metadata.role_title}"]
        if jd.responsibilities:
            lines.append("Responsibilities:")
            lines.extend([f"- {r}" for r in jd.responsibilities])
            
        text = "\n".join(lines)
        return SemanticDocument(
            id=jd_id,
            doc_type="JD_ROLE",
            text=text,
            metadata={"role_title": jd.metadata.role_title}
        )

    def build_requirement_documents(self, jd_id: str, jd: JDKnowledge) -> List[SemanticDocument]:
        """Builds individual semantic representations for each requirement."""
        docs = []
        for idx, req in enumerate(jd.requirements):
            docs.append(SemanticDocument(
                id=f"{jd_id}_req_{idx}",
                doc_type="JD_REQUIREMENT",
                text=req.description,
                metadata={"req_type": req.req_type.value, "extracted_skills": req.extracted_skills}
            ))
        return docs


class CandidateDocumentBuilder:
    """Creates SemanticDocuments from a CandidateIntelligence object."""
    
    def build_experience_document(self, candidate: CandidateIntelligence) -> SemanticDocument:
        """Builds a semantic representation of the candidate's career history."""
        cand_id = candidate.profile.candidate_id
        lines = []
        for job in candidate.career_history:
            lines.append(f"Title: {job.title} at {job.company_name}")
            if job.description:
                lines.append(f"Description: {job.description}")
                
        text = "\n".join(lines) if lines else "No career history provided."
        
        return SemanticDocument(
            id=cand_id,
            doc_type="CANDIDATE_EXPERIENCE",
            text=text,
            metadata={"years_experience": candidate.timeline_metadata.total_years_experience}
        )

    def build_skills_document(self, candidate: CandidateIntelligence) -> SemanticDocument:
        """Builds a semantic representation of the candidate's skills."""
        cand_id = candidate.profile.candidate_id
        
        # We only use skills present in the data, strictly no hallucinations.
        skill_names = [s.name for s in candidate.skills]
        text = "Skills: " + ", ".join(skill_names) if skill_names else "No skills explicitly listed."
        
        return SemanticDocument(
            id=cand_id,
            doc_type="CANDIDATE_SKILLS",
            text=text,
            metadata={"total_skills": candidate.skill_metadata.total_skills}
        )
