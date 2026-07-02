"""
Submission-compliant CSV Writer.
"""

import csv
import os
from typing import List, Tuple
from redrob.models.ranking import RankingResult
from redrob.models.explanation import ExplanationResult
from redrob.core.logger import logger

class CSVWriter:
    """Writes the Top-K results to a CSV file strictly matching submission requirements."""
    
    def __init__(self, output_path: str) -> None:
        self.output_path = output_path

    def write(self, results: List[Tuple[RankingResult, ExplanationResult]]) -> None:
        """
        Writes the results to CSV.
        """
        logger.info(f"Writing {len(results)} candidates to {self.output_path}...")
        
        try:
            out_dir = os.path.dirname(self.output_path)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)
            with open(self.output_path, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Official Header format
                writer.writerow(["candidate_id", "rank", "score", "reasoning"])
                
                for rank_idx, (ranking, explanation) in enumerate(results, start=1):
                    reasoning_str = explanation.strengths_explanation
                    if explanation.gaps_explanation:
                        reasoning_str += " " + explanation.gaps_explanation
                        
                    writer.writerow([
                        ranking.candidate_id,
                        rank_idx,
                        f"{ranking.final_score:.3f}",
                        reasoning_str
                    ])
                    
            logger.info("CSV generation complete.")
        except Exception as e:
            logger.error(f"Failed to write CSV: {e}", exc_info=True)
