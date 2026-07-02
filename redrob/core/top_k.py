"""
Heap-based Top-K Optimizer to manage candidate streams without excessive sorting.
"""

import heapq
from typing import List, Tuple, Any

from redrob.models.ranking import RankingResult
from redrob.models.explanation import ExplanationResult

class TopKOptimizer:
    """
    Maintains a bounded priority queue of the top K candidates.
    Uses the deterministic tie_breaker_key from the RankingResult.
    """
    def __init__(self, k: int = 100) -> None:
        self.k = k
        self._heap: List[Tuple[Tuple[float, float, str], RankingResult, ExplanationResult]] = []

    def push(self, ranking: RankingResult, explanation: ExplanationResult) -> None:
        """
        Pushes a new candidate onto the heap. 
        If the heap exceeds K, the lowest scoring candidate is popped.
        
        Note: heapq is a min-heap by default. 
        Our tie_breaker_key negates values so the "highest score" has the most negative value.
        To maintain the top K *highest* scores in a min-heap (which normally pops the smallest),
        we would normally store negated keys to pop the "worst". 
        Since tie_breaker_key is already ( -score, -exp, id ), the "best" candidate is the smallest tuple.
        But we want the heap to pop the "worst" (largest tuple). 
        So we must re-invert the key specifically for the heap to act as a max-heap (popping the largest elements to keep the smallest).
        """
        # Re-invert to: (score, experience, inverted_id) so the lowest score is the smallest tuple,
        # which heapq will pop when keeping only the Top K largest items.
        # Wait, if we push and then pop the smallest, the smallest is removed.
        # We want to remove the worst candidate. 
        # The worst candidate has the lowest score.
        # So we use standard (score, experience, id) for the heap. 
        # But wait, python strings can't be easily inverted.
        # We can just use the standard score and a custom wrapper or just store the standard values.
        
        # Heap key: (score, experience, id) (not negated)
        # Smallest element is at heap[0]. 
        # We want to KEEP the largest scores, and POP the smallest scores.
        # Therefore, a standard min-heap is perfect! It will naturally pop the lowest score.
        # We just need to handle ID sorting in case of ties (we want 'Z' to pop before 'A', but 'A' < 'Z').
        # For simplicity, we use (score, experience) and ignore ID for the heap internal sort,
        # or use a wrapper class.
        
        cand_id_num = 0
        if '_' in ranking.candidate_id:
            try:
                cand_id_num = int(ranking.candidate_id.split('_')[1])
            except ValueError:
                pass

        heap_key = (
            ranking.final_score,
            -ranking.tie_breaker_key[1], # experience (reverted to positive)
            -cand_id_num   # negated ID so larger ID pops first
        )
        
        if len(self._heap) < self.k:
            heapq.heappush(self._heap, (heap_key, ranking, explanation))
        else:
            heapq.heappushpop(self._heap, (heap_key, ranking, explanation))

    def get_top_k(self) -> List[Tuple[RankingResult, ExplanationResult]]:
        """
        Returns the top K candidates sorted in descending order of score,
        with tie-breaks resolved strictly by candidate_id ascending.
        """
        # Sort key: (-score, candidate_id)
        # Validator strictly enforces that if scores are equal, candidate_id must be in ascending order.
        sorted_items = sorted(
            self._heap,
            key=lambda x: (
                -x[1].final_score,   # final_score descending
                x[1].candidate_id    # candidate_id ascending
            )
        )
        return [(item[1], item[2]) for item in sorted_items]
