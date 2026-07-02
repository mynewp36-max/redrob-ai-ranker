"""
Domain models for semantic representations and results.
"""

from typing import Dict, Any, List
from pydantic import BaseModel, Field

class SemanticDocument(BaseModel):
    """
    Represents a structured block of text intended for vector embedding.
    """
    id: str = Field(..., description="Unique identifier (e.g., candidate ID or JD ID)")
    doc_type: str = Field(..., description="E.g., 'CANDIDATE_PROFILE', 'JD_REQUIREMENTS'")
    text: str = Field(..., description="The cohesive text to embed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Source context metadata")

class SemanticResult(BaseModel):
    """
    The output of a semantic comparison between two SemanticDocuments.
    """
    query_id: str
    target_id: str
    similarity_score: float = Field(..., ge=-1.0, le=1.0)
    confidence: float = Field(1.0, ge=0.0, le=1.0, description="Confidence of the score")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata explaining the match context")
