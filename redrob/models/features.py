"""
Domain models for Feature Engineering.
"""

from typing import Dict
from pydantic import BaseModel, Field

class FeatureVector(BaseModel):
    """
    A unified mathematical representation of a candidate's features.
    All values should strictly be normalized between 0.0 and 1.0 where possible.
    """
    candidate_id: str = Field(..., description="The ID of the candidate these features belong to.")
    features: Dict[str, float] = Field(default_factory=dict, description="Flattened dictionary of normalized features.")
    
    def get(self, key: str, default: float = 0.0) -> float:
        return self.features.get(key, default)
        
    def update(self, new_features: Dict[str, float]) -> None:
        self.features.update(new_features)
