"""
Parsers for extracting raw sections from Job Description text/dictionaries.
"""

from typing import Dict, Any, List
import re

from redrob.core.logger import logger

class JDRawParser:
    """
    Parses a raw dictionary representing a JD into its constituent raw lists/strings.
    Assumes the input might be partially structured or mostly text blocks.
    """
    
    def extract_role_title(self, raw_jd: Dict[str, Any]) -> str:
        return str(raw_jd.get("title") or raw_jd.get("role_title") or "Unknown Role")

    def extract_location_info(self, raw_jd: Dict[str, Any]) -> str:
        return str(raw_jd.get("location") or "Unknown Location")

    def extract_work_mode(self, raw_jd: Dict[str, Any]) -> str:
        mode = str(raw_jd.get("work_mode") or "").lower()
        if "remote" in mode:
            return "Remote"
        elif "hybrid" in mode:
            return "Hybrid"
        elif "on-site" in mode or "onsite" in mode:
            return "On-site"
        return "Unspecified"

    def extract_experience_bounds(self, raw_jd: Dict[str, Any]) -> tuple[float | None, float | None]:
        """Attempts to parse min/max experience from explicit fields or heuristics."""
        min_exp = raw_jd.get("min_experience_years")
        max_exp = raw_jd.get("max_experience_years")
        
        try:
            min_val = float(min_exp) if min_exp is not None else None
            max_val = float(max_exp) if max_exp is not None else None
            return min_val, max_val
        except ValueError:
            pass
            
        # Very rudimentary fallback heuristic if it's a string like "3-5 years"
        exp_str = str(raw_jd.get("experience", "")).lower()
        match = re.search(r'(\d+)\s*-\s*(\d+)\s*years?', exp_str)
        if match:
            return float(match.group(1)), float(match.group(2))
            
        match_single = re.search(r'(\d+)\+?\s*years?', exp_str)
        if match_single:
            return float(match_single.group(1)), None

        return None, None

    def extract_raw_requirements(self, raw_jd: Dict[str, Any]) -> List[str]:
        """Extracts requirement strings."""
        reqs = raw_jd.get("requirements")
        if isinstance(reqs, list):
            return [str(r) for r in reqs]
        elif isinstance(reqs, str):
            # Split by newline if it's a block of text
            return [line.strip() for line in reqs.split('\n') if line.strip()]
        return []

    def extract_raw_responsibilities(self, raw_jd: Dict[str, Any]) -> List[str]:
        """Extracts responsibility strings."""
        resp = raw_jd.get("responsibilities")
        if isinstance(resp, list):
            return [str(r) for r in resp]
        elif isinstance(resp, str):
            return [line.strip() for line in resp.split('\n') if line.strip()]
        return []
