"""
Configurable Taxonomy Manager.
Loads skills and categories from an external YAML configuration.
"""

import os
import yaml
from typing import Dict, List, Set

from redrob.core.logger import logger
from redrob.core.exceptions import ConfigurationError

DEFAULT_TAXONOMY_PATH = "config/taxonomy.yaml"

class TaxonomyManager:
    """
    Loads and manages the skill taxonomy from configuration.
    Provides O(1) lookups for skill matching.
    """
    def __init__(self, config_path: str = DEFAULT_TAXONOMY_PATH) -> None:
        self.config_path = config_path
        self._categories: Dict[str, List[str]] = {}
        # Pre-compute a set of lowercase keywords for fast extraction
        self._keyword_set: Set[str] = set()
        # Mapping from lowercase keyword to original proper case
        self._proper_case_map: Dict[str, str] = {}
        
        self.load()

    def load(self) -> None:
        """Loads the taxonomy from the YAML file."""
        if not os.path.exists(self.config_path):
            logger.warning(f"Taxonomy config not found at '{self.config_path}'. Proceeding with empty taxonomy.")
            return

        with open(self.config_path, "r", encoding="utf-8") as f:
            try:
                data = yaml.safe_load(f) or {}
                skills_list = data.get("skills", [])
                
                for item in skills_list:
                    cat = item.get("category", "Uncategorized")
                    keywords = item.get("keywords", [])
                    self._categories[cat] = keywords
                    
                    for kw in keywords:
                        kw_lower = kw.lower()
                        self._keyword_set.add(kw_lower)
                        self._proper_case_map[kw_lower] = kw
                        
                logger.info(f"Taxonomy loaded successfully with {len(self._keyword_set)} keywords across {len(self._categories)} categories.")
            except yaml.YAMLError as e:
                raise ConfigurationError(f"Failed to parse taxonomy file '{self.config_path}': {e}")

    def get_all_keywords_lower(self) -> Set[str]:
        """Returns the set of all taxonomy keywords in lowercase for matching."""
        return self._keyword_set
        
    def get_proper_name(self, keyword_lower: str) -> str:
        """Returns the properly capitalized name for a matched lowercase keyword."""
        return self._proper_case_map.get(keyword_lower, keyword_lower)

# Singleton instance
taxonomy = TaxonomyManager()
