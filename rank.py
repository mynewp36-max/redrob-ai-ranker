#!/usr/bin/env python3
"""
Production CLI entrypoint for redrob-ai-ranker.
"""

import argparse
import sys
import os
import json
from typing import Dict, Any

from redrob.core.logger import logger
from redrob.config.manager import config
from redrob.app import AppContainer
from redrob.models.jd import JDKnowledge
from redrob.utils.csv_writer import CSVWriter

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Redrob AI Ranker: Stream, evaluate, and rank candidates.")
    parser.add_argument("--candidates", type=str, required=True, help="Path to candidates.jsonl file")
    parser.add_argument("--job", type=str, required=True, help="Job Description (.docx/.txt/.json)")
    parser.add_argument("--output", type=str, required=True, help="Path to output submission CSV")
    parser.add_argument("--config", type=str, default="config/ranking.yaml", help="Path to main config.yaml")
    parser.add_argument("--top-k", type=int, default=100, help="Number of top candidates to keep")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    return parser.parse_args()

def load_jd(filepath: str) -> JDKnowledge:
    """Loads a raw JD (docx, txt, json) and converts it to JDKnowledge."""
    from redrob.services.jd.document_loader import DocumentLoader, JDTextParser
    from redrob.services.jd.builder import JDKnowledgeBuilder
    
    loader = DocumentLoader()
    parser = JDTextParser()
    builder = JDKnowledgeBuilder()
    
    try:
        content = loader.load(filepath)
        if isinstance(content, str):
            raw_jd = parser.parse(content)
        else:
            raw_jd = content
            
        return builder.build(raw_jd)
    except Exception as e:
        logger.error(f"Failed to load JD: {e}")
        sys.exit(1)

def run_validator(csv_path: str) -> None:
    """Hooks into an external validator if specified."""
    import subprocess
    validator_cmd = config.get("app.validator_command")
    if validator_cmd:
        logger.info(f"Running official validator: {validator_cmd} {csv_path}")
        try:
            result = subprocess.run(f"{validator_cmd} {csv_path}", shell=True, capture_output=True, text=True)
            if result.returncode != 0:
                logger.error("Validation FAILED!")
                logger.error(result.stdout)
                logger.error(result.stderr)
            else:
                logger.info("Validation PASSED successfully.")
                logger.info(result.stdout)
        except Exception as e:
            logger.error(f"Failed to execute validator: {e}")
    else:
        logger.warning("No official validator configured. Skipping automatic validation.")

def main() -> None:
    args = parse_args()
    
    # Always ensure config is loaded based on args
    config.config_path = args.config
    config.load_config()
    
    # Calculate total candidates for progress reporting
    try:
        total_candidates = sum(1 for _ in open(args.candidates, 'rb'))
    except Exception:
        total_candidates = 0

    # Configure logging
    if args.verbose:
        import logging
        if total_candidates <= 1000:
            logger.setLevel(logging.DEBUG)
        else:
            logger.warning("Verbose mode disabled for per-candidate logs: dataset >1000 records.")
            
    # Load JD
    jd = load_jd(args.job)
    
    # Initialize Orchestrator via DI
    try:
        orchestrator = AppContainer.get_orchestrator()
    except Exception as e:
        logger.error(f"Failed to initialize Application Container: {e}")
        sys.exit(1)
        
    # Run streaming pipeline
    top_k_results = orchestrator.run(args.candidates, jd, args.top_k, total_count=total_candidates)
    
    # Output to CSV
    csv_writer = CSVWriter(args.output)
    csv_writer.write(top_k_results)
    
    # Run Official Validator
    run_validator(args.output)
    
if __name__ == "__main__":
    main()
