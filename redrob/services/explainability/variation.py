"""
Template manager that provides deterministic variation.
"""

import hashlib
from typing import List, Dict, Any

class VariationEngine:
    """
    Selects sentence structures based on a deterministic hash of the candidate ID.
    This avoids repetitive "Candidate has X. Candidate lacks Y." outputs across
    thousands of rows, without resorting to LLM generation.
    """
    
    STRENGTH_TEMPLATES = [
        "Candidate shows a strong foundation with {exp} years of experience and matches skills: {skills}.",
        "A solid match driven by {exp} years of history and key skills like {skills}.",
        "Demonstrates strong capability through {exp} years of experience, explicitly matching {skills}."
    ]
    
    GAP_TEMPLATES = [
        "However, they appear to lack required skills: {skills}.",
        "A notable gap is the absence of mandatory skills such as {skills}.",
        "They fall short on key requirements, specifically missing {skills}."
    ]
    
    EXP_TEMPLATES = [
        "Candidate brings {exp} years of relevant experience.",
        "Demonstrates a solid background with {exp} years of experience.",
        "Profile indicates {exp} years of professional history."
    ]
    
    def _select_template(self, candidate_id: str, templates: List[str]) -> str:
        """Deterministically picks a template using a hash of the ID."""
        if not templates:
            return ""
        hash_val = int(hashlib.md5(candidate_id.encode('utf-8')).hexdigest()[:8], 16)
        return templates[hash_val % len(templates)]

    def generate_strength_sentence(self, candidate_id: str, strengths: Dict[str, Any]) -> str:
        parts = []
        if "experience" in strengths and "top_skills" in strengths:
            template = self._select_template(candidate_id, self.STRENGTH_TEMPLATES)
            skills_str = ", ".join(strengths["top_skills"])
            exp = round(strengths["experience"], 1)
            parts.append(template.format(exp=exp, skills=skills_str))
        elif "top_skills" in strengths:
            skills_str = ", ".join(strengths["top_skills"])
            parts.append(f"Candidate possesses key required skills including {skills_str}.")
        elif "experience" in strengths:
            template = self._select_template(candidate_id, self.EXP_TEMPLATES)
            parts.append(template.format(exp=round(strengths['experience'], 1)))
            
        if "strongest_req" in strengths:
            req = strengths["strongest_req"]
            req_templates = [
                f"Strongest match is for the requirement: '{req}'.",
                f"They align best with the requirement: '{req}'.",
                f"Notably, they fulfill the requirement: '{req}'."
            ]
            parts.append(self._select_template(candidate_id, req_templates))
            
        if not parts:
            return "Candidate meets baseline qualifications."
            
        return " ".join(parts)

    def generate_gap_sentence(self, candidate_id: str, gaps: Dict[str, Any]) -> str:
        sentences = []
        if "missing_skills" in gaps:
            template = self._select_template(candidate_id, self.GAP_TEMPLATES)
            skills_str = ", ".join(gaps["missing_skills"])
            sentences.append(template.format(skills=skills_str))
            
        if "top_missing_req" in gaps:
            req = gaps["top_missing_req"]
            req_templates = [
                f"Top missing requirement: '{req}'.",
                f"A major gap is the requirement: '{req}'.",
                f"They appear to miss the requirement: '{req}'."
            ]
            sentences.append(self._select_template(candidate_id, req_templates))
            
        if "career_gap" in gaps:
            sentences.append("Note: Profile indicates a potential career gap.")
            
        return " ".join(sentences).strip()
