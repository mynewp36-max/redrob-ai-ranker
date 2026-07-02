"""
Candidate Validator.

Performs schema-aware validation using Pydantic. Implements soft failures
to ensure the pipeline continues processing even when encountering malformed data.
"""

from typing import Any, Dict, Iterator, List, Optional, Tuple
from pydantic import BaseModel, Field, ValidationError

from redrob.core.logger import logger

class CandidateSchema(BaseModel):
    """
    Base schema for a candidate profile.
    Fields can be adjusted as business logic evolves.
    """
    id: str = Field(..., description="Unique identifier for the candidate")
    name: str = Field(..., description="Full name of the candidate")
    skills: List[str] = Field(default_factory=list, description="List of technical skills")
    experience_years: Optional[float] = Field(None, description="Total years of experience")
    
    model_config = {"extra": "allow"}

class CandidateValidator:
    """
    Validates candidate dictionaries against the CandidateSchema.
    """
    def __init__(self, schema: type[BaseModel] = CandidateSchema) -> None:
        self.schema = schema

    def validate(self, raw_candidate: Dict[str, Any]) -> Tuple[Optional[BaseModel], Optional[str]]:
        """
        Validates a single candidate dictionary.
        
        Args:
            raw_candidate: Dictionary containing candidate data.
            
        Returns:
            A tuple of (validated_model, error_message).
            If valid, error_message is None.
            If invalid, validated_model is None and error_message contains details.
        """
        try:
            validated = self.schema.model_validate(raw_candidate)
            return validated, None
        except ValidationError as e:
            # Extract missing fields or validation issues for cleaner logging
            errors = e.errors()
            error_details = ", ".join([f"{err['loc'][0]}: {err['msg']}" for err in errors])
            return None, error_details

    def validate_stream(
        self, 
        candidate_stream: Iterator[Dict[str, Any]]
    ) -> Iterator[BaseModel]:
        """
        Consumes a stream of raw dictionaries and yields only valid candidate models.
        Implements soft failures by logging errors and dropping invalid rows.
        
        Args:
            candidate_stream: Iterator yielding raw candidate dictionaries.
            
        Yields:
            Validated CandidateSchema instances.
        """
        logger.info("Starting candidate validation stream...")
        valid_count = 0
        invalid_count = 0
        
        for raw in candidate_stream:
            validated, error = self.validate(raw)
            if validated:
                valid_count += 1
                yield validated
            else:
                invalid_count += 1
                candidate_id = raw.get("id", "UNKNOWN_ID")
                logger.debug(
                    f"Candidate validation failed for ID '{candidate_id}'. "
                    f"Reasons: {error}"
                )
                
        logger.info(f"Validation complete. Valid: {valid_count}, Invalid/Dropped: {invalid_count}")
