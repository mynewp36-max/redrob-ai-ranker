"""
Configurable normalization utilities for feature engineering.
"""
import math
from typing import Optional
from redrob.config.manager import config

class FeatureNormalizer:
    """Base interface for all normalizers."""
    
    @staticmethod
    def min_max(value: float, min_val: float, max_val: float) -> float:
        """Standard Min-Max scaling, clamped to [0.0, 1.0]."""
        if max_val <= min_val:
            return 0.0
        normalized = (value - min_val) / (max_val - min_val)
        return max(0.0, min(1.0, normalized))

    @staticmethod
    def log_scale(value: float, base: float = 10.0, max_expected: float = 100.0) -> float:
        """
        Logarithmic scaling for heavy-tailed counts (like skills).
        Clamps to [0.0, 1.0].
        """
        if value <= 0:
            return 0.0
        log_val = math.log(value + 1, base)
        max_log = math.log(max_expected + 1, base)
        normalized = log_val / max_log if max_log > 0 else 0.0
        return max(0.0, min(1.0, normalized))

class ConfiguredNormalizer:
    """
    Normalizes specific feature types based on bounds defined in config.yaml.
    """
    
    @staticmethod
    def normalize_experience(years: Optional[float]) -> float:
        if not years:
            return 0.0
        # Example: Fetching max experience bound from config, default 25
        max_exp = float(config.get("features.max_experience_years", 25.0))
        return FeatureNormalizer.min_max(years, 0.0, max_exp)
        
    @staticmethod
    def normalize_skill_count(count: int) -> float:
        if count <= 0:
            return 0.0
        # Example: Log normalize skill counts assuming max 50 expected
        max_skills = float(config.get("features.max_skills", 50.0))
        return FeatureNormalizer.log_scale(float(count), max_expected=max_skills)

    @staticmethod
    def normalize_days(days: Optional[int], max_days: int = 90) -> float:
        if days is None:
            return 0.0
        # Inverse mapping: fewer days = higher score (e.g., notice period)
        clamped = max(0.0, min(float(max_days), float(days)))
        return 1.0 - (clamped / float(max_days))
