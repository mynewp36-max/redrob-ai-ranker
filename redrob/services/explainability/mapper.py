"""
Maps candidate skills against JD requirements.
"""

from typing import Tuple, List, Set, Optional
from redrob.models.intelligence import CandidateIntelligence
from redrob.models.jd import JDKnowledge

class JDMapper:
    """Computes explicit intersections between candidate skills and JD requirements."""
    
    def map_skills(self, candidate: CandidateIntelligence, jd: JDKnowledge) -> Tuple[List[str], List[str], List[str], Optional[str], Optional[str]]:
        """
        Returns:
            Tuple of (matched_mandatory, matched_preferred, missing_mandatory, strongest_match_req, top_missing_req)
        """
        # We assume candidate skills are normalized strings from the taxonomy
        cand_skills: Set[str] = {s.name for s in candidate.skills}
        
        jd_mandatory_skills: Set[str] = set()
        jd_preferred_skills: Set[str] = set()
        
        for req in jd.mandatory_requirements:
            jd_mandatory_skills.update(req.extracted_skills)
            
        for req in jd.preferred_requirements:
            jd_preferred_skills.update(req.extracted_skills)
            
        matched_mandatory = sorted(list(jd_mandatory_skills.intersection(cand_skills)))
        missing_mandatory = sorted(list(jd_mandatory_skills.difference(cand_skills)))
        matched_preferred = sorted(list(jd_preferred_skills.intersection(cand_skills)))
        
        strongest_match_req = None
        max_matched_skills = -1
        
        for req in jd.mandatory_requirements:
            if not req.extracted_skills:
                continue
            req_skills = set(req.extracted_skills)
            matched = len(req_skills.intersection(cand_skills))
            if matched > max_matched_skills:
                max_matched_skills = matched
                strongest_match_req = req.description
                
        if max_matched_skills <= 0:
            for req in jd.preferred_requirements:
                if not req.extracted_skills:
                    continue
                req_skills = set(req.extracted_skills)
                matched = len(req_skills.intersection(cand_skills))
                if matched > max_matched_skills:
                    max_matched_skills = matched
                    strongest_match_req = req.description
                    
        if max_matched_skills <= 0:
            strongest_match_req = None
            
        top_missing_req = None
        max_missing_skills = -1
        
        for req in jd.mandatory_requirements:
            if not req.extracted_skills:
                continue
            req_skills = set(req.extracted_skills)
            missing = len(req_skills.difference(cand_skills))
            if missing > max_missing_skills:
                max_missing_skills = missing
                top_missing_req = req.description
                
        if max_missing_skills <= 0:
            top_missing_req = None
        
        return matched_mandatory, matched_preferred, missing_mandatory, strongest_match_req, top_missing_req
