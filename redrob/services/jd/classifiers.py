"""
Classifiers for categorizing requirement strings and extracting skills via taxonomy.
"""

import re
from typing import List

from redrob.models.jd import RequirementType
from redrob.services.taxonomy.manager import taxonomy
from redrob.core.logger import logger

class RequirementClassifier:
    """Classifies a requirement string into a RequirementType based on heuristic cues."""
    
    def classify(self, text: str) -> RequirementType:
        text_lower = text.lower()
        
        # Heuristics for constraints
        if any(cue in text_lower for cue in ["must be located in", "citizenship", "requires clearance"]):
            return RequirementType.CONSTRAINT
            
        # Heuristics for bonus/preferred
        if any(cue in text_lower for cue in ["bonus", "plus", "nice to have"]):
            return RequirementType.BONUS
            
        if any(cue in text_lower for cue in ["preferred", "ideally", "desired"]):
            return RequirementType.PREFERRED
            
        if any(cue in text_lower for cue in ["optional"]):
            return RequirementType.OPTIONAL
            
        # Default to mandatory
        return RequirementType.MANDATORY

class SkillExtractor:
    """Extracts skills from text using the configured TaxonomyManager."""
    
    def __init__(self) -> None:
        # Pre-compile regex boundaries to ensure we match whole words only, avoiding partial matches (e.g. "go" in "good")
        self.keywords = taxonomy.get_all_keywords_lower()
        # Sort by length descending to match longest phrases first (e.g., "Machine Learning" before "Machine")
        sorted_kw = sorted(list(self.keywords), key=len, reverse=True)
        if sorted_kw:
            # Escape regex special chars in keywords
            escaped = [re.escape(kw) for kw in sorted_kw]
            pattern = r'\b(' + '|'.join(escaped) + r')\b'
            self.regex = re.compile(pattern, flags=re.IGNORECASE)
        else:
            self.regex = None

    def extract(self, text: str) -> List[str]:
        """Finds all taxonomy skills mentioned in the text."""
        if not self.regex or not text:
            return []
            
        matches = self.regex.findall(text)
        # Deduplicate and map back to proper case
        found = set()
        for match in matches:
            proper_name = taxonomy.get_proper_name(match.lower())
            found.add(proper_name)
            
        return sorted(list(found))
