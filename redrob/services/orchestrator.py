"""
Streaming Execution Pipeline Orchestrator.
"""

from typing import Dict, Any, List, Tuple

from redrob.core.logger import logger
from redrob.services.loader import JSONLLoader
from redrob.services.validator import CandidateValidator
from redrob.services.intelligence.builder import FeatureBuilder as CandidateBuilder
from redrob.services.features.aggregator import FeatureAggregator
from redrob.services.semantic.providers import IEmbeddingProvider
from redrob.services.semantic.builders import CandidateDocumentBuilder, JDDocumentBuilder
from redrob.services.semantic.similarity import cosine_similarity
from redrob.services.ranking.engine import RankingEngine
from redrob.services.explainability.generator import ReasonGenerator

from redrob.models.jd import JDKnowledge
from redrob.core.top_k import TopKOptimizer
from redrob.utils.reporter import ExecutionReporter
from redrob.core.checkpoint import CheckpointManager

class Orchestrator:
    """Executes the core streaming ranking loop safely and efficiently."""
    
    def __init__(
        self,
        validator: CandidateValidator,
        cand_builder: CandidateBuilder,
        feature_aggregator: FeatureAggregator,
        embedding_provider: IEmbeddingProvider,
        ranking_engine: RankingEngine,
        reason_generator: ReasonGenerator
    ) -> None:
        self.validator = validator
        self.cand_builder = cand_builder
        self.feature_aggregator = feature_aggregator
        self.embedding_provider = embedding_provider
        self.ranking_engine = ranking_engine
        self.reason_generator = reason_generator
        
        self.cand_doc_builder = CandidateDocumentBuilder()
        self.jd_doc_builder = JDDocumentBuilder()
        self.checkpoint_manager = CheckpointManager()

    def run(self, candidates_file: str, jd: JDKnowledge, top_k: int = 100, total_count: int = 0, on_progress = None) -> List[Any]:
        """Runs the streaming pipeline over the candidates_file."""
        reporter = ExecutionReporter(total_count=total_count)
        optimizer = TopKOptimizer(k=top_k)
        loader = JSONLLoader(candidates_file, progress_interval=5000)
        
        # Pre-compute JD Embeddings (just the main role doc for simplicity)
        jd_doc = self.jd_doc_builder.build_role_document("JD_1", jd)
        jd_vector = self.embedding_provider.embed(jd_doc.text)
        
        # Checkpoint recovery
        start_index = 0
        state = self.checkpoint_manager.load()
        if state:
            start_index, optimizer = state
            optimizer.k = top_k  # enforce current top_k, not stale checkpointed value
            reporter.processed = start_index

        # Report progress every few hundred candidates
        interval = max(1, min(200, total_count // 200)) if total_count > 0 else 200

        # Main Streaming Loop
        for idx, raw_candidate in enumerate(loader.stream()):
            if idx < start_index:
                continue
                
            try:
                # 1. Validate
                valid_cand, err = self.validator.validate(raw_candidate)
                if err:
                    logger.warning(f"Validation failed for row {idx}: {err}")
                    reporter.skip()
                    continue
                    
                # 2. Candidate Intelligence
                intel = self.cand_builder.build(valid_cand.model_dump())
                
                # 3. Feature Engineering
                feature_vector = self.feature_aggregator.aggregate(intel)
                
                # 4. Semantic Engine
                cand_doc = self.cand_doc_builder.build_experience_document(intel)
                cand_vector = self.embedding_provider.embed(cand_doc.text)
                semantic_score = cosine_similarity(jd_vector, cand_vector)
                
                # 5. Ranking Engine
                ranking = self.ranking_engine.rank(feature_vector, semantic_score, jd)
                
                # 6. Reason Generator (Explainability)
                explanation = self.reason_generator.generate(intel, jd, ranking)
                
                # 7. Push to Heap (Drop Intelligence object to free memory immediately)
                optimizer.push(ranking, explanation)
                
                reporter.update()
                
                # Report progress periodically
                total_handled = reporter.processed + reporter.skipped
                if on_progress and (total_handled % interval == 0 or total_handled == total_count):
                    on_progress(processed=total_handled, total=total_count, skipped=reporter.skipped)
                
                # Checkpoint every 5,000 records
                if reporter.processed > 0 and reporter.processed % 5000 == 0:
                    self.checkpoint_manager.save(idx + 1, optimizer)
                    
            except Exception as e:
                logger.error(f"Failed processing row {idx}: {e}", exc_info=True)
                reporter.skip()
                
                total_handled = reporter.processed + reporter.skipped
                if on_progress and (total_handled % interval == 0 or total_handled == total_count):
                    on_progress(processed=total_handled, total=total_count, skipped=reporter.skipped)

        # Final Cleanup
        final_results = optimizer.get_top_k()
        top_score = final_results[0][0].final_score if final_results else 0.0
        
        reporter.summarize(top_score)
        self.checkpoint_manager.clear()
        
        if on_progress:
            on_progress(processed=reporter.processed + reporter.skipped, total=total_count, force_stage="Export", force_complete=True, skipped=reporter.skipped)
        
        return final_results
