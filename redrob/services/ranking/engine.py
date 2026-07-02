"""
The orchestrating Decision Engine.
"""

from typing import Optional
from redrob.models.features import FeatureVector
from redrob.models.jd import JDKnowledge
from redrob.models.ranking import RankingResult
from redrob.core.logger import logger
from redrob.utils.timer import timer

from redrob.services.ranking.aggregation import ScoreAggregator
from redrob.services.ranking.modifiers import ModifierEngine
from redrob.services.ranking.rules import RuleEvaluator
from redrob.services.ranking.confidence import ConfidenceEstimator
from redrob.services.ranking.tie_breaker import TieBreaker

class RankingEngine:
    """
    Coordinates score aggregation, modifiers, rules, and confidence
    to produce the final RankingResult.
    """
    def __init__(self) -> None:
        self.aggregator = ScoreAggregator()
        self.modifier = ModifierEngine()
        self.evaluator = RuleEvaluator()
        self.confidence_estimator = ConfidenceEstimator()
        self.tie_breaker = TieBreaker()
        self._cand_count = 0

    @timer("RankingEngine.rank")
    def rank(
        self, 
        feature_vector: FeatureVector, 
        semantic_score: float = 0.0, 
        jd: Optional[JDKnowledge] = None
    ) -> RankingResult:
        """
        Executes the full ranking pipeline for a single candidate.
        """
        cand_id = feature_vector.candidate_id
        logger.debug(f"Executing ranking pipeline for candidate '{cand_id}'")
        
        reasoning = []
        
        # 1. Baseline Aggregation
        baseline_score = self.aggregator.aggregate(feature_vector, semantic_score)
        
        # 2. Modifiers
        net_modifier, mod_reasons = self.modifier.evaluate(feature_vector)
        final_score = baseline_score + net_modifier
        reasoning.extend(mod_reasons)
        
        # 3. Rules & Hard Constraints
        is_qualified, rule_reasons = self.evaluator.evaluate(final_score, feature_vector, jd)
        reasoning.extend(rule_reasons)
        
        # 4. Confidence
        confidence, conf_reasons = self.confidence_estimator.estimate(feature_vector)
        reasoning.extend(conf_reasons)
        
        # 5. Tie Breaking
        tie_key = self.tie_breaker.generate_key(final_score, feature_vector)
        
        self._cand_count += 1
        if self._cand_count <= 3:
            print("========================================")
            print(f"CANDIDATE: {cand_id}")
            print(f"EXTRACTED FEATURES: {feature_vector.features}")
            print(f"SEMANTIC SCORE: {semantic_score}")
            print(f"WEIGHTED/BASELINE SCORE: {baseline_score}")
            print(f"FINAL SCORE: {final_score}")
            print(f"RULE SCORE / QUALIFIED: {is_qualified}")
            print(f"EXPLANATION / REASONING: {reasoning}")
            print("========================================")
            
        return RankingResult(
            candidate_id=cand_id,
            baseline_score=baseline_score,
            final_score=final_score,
            confidence_score=confidence,
            is_qualified=is_qualified,
            reasoning=reasoning,
            tie_breaker_key=tie_key
        )
