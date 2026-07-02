"""
Feature Aggregator orchestrator.
"""

from typing import List

from redrob.core.logger import logger
from redrob.models.intelligence import CandidateIntelligence
from redrob.models.features import FeatureVector
from redrob.services.features.builders import (
    IFeatureBuilder,
    ProfileFeatureBuilder,
    CareerFeatureBuilder,
    SkillsFeatureBuilder,
    EducationFeatureBuilder,
    AvailabilityReliabilityBuilder,
    RecruiterEngagementBuilder
)

class FeatureAggregator:
    """
    Combines outputs from multiple modular feature builders into a single FeatureVector.
    Utilizes dependency injection for builder management.
    """
    def __init__(self, builders: List[IFeatureBuilder] = None) -> None:
        if builders is None:
            # Default production builders
            self.builders = [
                ProfileFeatureBuilder(),
                CareerFeatureBuilder(),
                SkillsFeatureBuilder(),
                EducationFeatureBuilder(),
                AvailabilityReliabilityBuilder(),
                RecruiterEngagementBuilder()
            ]
        else:
            self.builders = builders

    def aggregate(self, candidate: CandidateIntelligence) -> FeatureVector:
        """
        Runs all injected builders against the candidate and aggregates the results.
        """
        cand_id = candidate.profile.candidate_id
        logger.debug(f"Aggregating features for candidate '{cand_id}'")
        
        vector = FeatureVector(candidate_id=cand_id)
        
        for builder in self.builders:
            try:
                features = builder.build(candidate)
                # Ensure all values are floats to prevent type issues down the line
                clean_features = {k: float(v) for k, v in features.items()}
                vector.update(clean_features)
            except Exception as e:
                logger.error(f"Error in builder '{type(builder).__name__}' for candidate '{cand_id}': {e}", exc_info=True)
                
        return vector
