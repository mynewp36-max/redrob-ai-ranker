"""
Core application setup and initialization.
"""

from redrob.config.manager import config
from redrob.core.logger import logger

class App:
    """
    Main application orchestrator for the redrob-ai-ranker.
    """
    def __init__(self) -> None:
        self.env = config.get("app.env", "development")
        self.debug = str(config.get("app.debug", "False")).lower() in ("true", "1", "yes")
        
        logger.info(f"Initializing Redrob AI Ranker in {self.env} mode.")
        if self.debug:
            logger.debug("Debug mode is enabled.")

    def run(self) -> None:
        """
        Starts the application lifecycle.
        """
        logger.info("Application starting up...")
        # Business logic for initialization will go here
        logger.info("Application initialized successfully.")

    def shutdown(self) -> None:
        """
        Gracefully shuts down the application.
        """
        logger.info("Application shutting down.")

from redrob.services.validator import CandidateValidator
from redrob.services.intelligence.builder import FeatureBuilder as CandidateBuilder
from redrob.services.features.aggregator import FeatureAggregator
from redrob.services.semantic.providers import ProviderFactory
from redrob.services.ranking.engine import RankingEngine
from redrob.services.explainability.generator import ReasonGenerator
from redrob.services.orchestrator import Orchestrator

class AppContainer:
    """Wires all system dependencies together."""
    
    @classmethod
    def get_orchestrator(cls) -> Orchestrator:
        """Instantiates all engines and returns the main Orchestrator."""
        
        validator = CandidateValidator()
        cand_builder = CandidateBuilder()
        feature_aggregator = FeatureAggregator()
        embedding_provider = ProviderFactory.create()
        ranking_engine = RankingEngine()
        reason_generator = ReasonGenerator()
        
        return Orchestrator(
            validator=validator,
            cand_builder=cand_builder,
            feature_aggregator=feature_aggregator,
            embedding_provider=embedding_provider,
            ranking_engine=ranking_engine,
            reason_generator=reason_generator
        )
