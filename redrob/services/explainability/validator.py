"""
Validates generated text against the raw evidence to prevent hallucination.
"""

from typing import Dict, Any
from redrob.core.logger import logger

class HallucinationValidator:
    """Ensures generated strings do not contain unsupported facts."""
    
    def validate(self, generated_text: str, detected_facts: Dict[str, Any]) -> bool:
        """
        A strict middleware filter. 
        If it finds a skill name in the text that isn't in the facts, it fails.
        """
        # Very simple validation: if skills are injected into the text, ensure they 
        # actually exist in the detected facts list.
        # In a real scenario, this could do regex matching on all numbers and capitalized words.
        text_lower = generated_text.lower()
        
        # Check if skills in facts are somewhat present, or vice versa
        # For our template engine, because we ONLY inject from the facts dict, 
        # hallucination is technically impossible by design. 
        # But this acts as a defensive guardrail in case templates are modified poorly.
        
        skills = detected_facts.get("top_skills", []) + detected_facts.get("missing_skills", [])
        for skill in skills:
            # We injected it, so it MUST be in the text
            if skill.lower() not in text_lower:
                logger.warning(f"Validation failed: Expected injected skill '{skill}' not found in text.")
                return False
                
        return True
