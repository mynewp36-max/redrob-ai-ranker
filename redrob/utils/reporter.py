"""
Progress, Speed, and Memory Reporting.
"""

import time
import tracemalloc
from redrob.core.logger import logger

class ExecutionReporter:
    """Tracks and reports streaming metrics."""
    
    def __init__(self, total_count: int = 0) -> None:
        self.start_time = time.time()
        self.processed = 0
        self.skipped = 0
        self.total_count = total_count
        tracemalloc.start()

    def update(self, count: int = 1) -> None:
        self.processed += count
        
        # Log progress every 5000 candidates
        if self.processed % 5000 == 0:
            elapsed = time.time() - self.start_time
            speed = self.processed / elapsed if elapsed > 0 else 0
            current_mem, peak_mem = tracemalloc.get_traced_memory()
            
            total_str = str(self.total_count) if self.total_count > 0 else "?"
            logger.info(
                f"Processed: {self.processed} / {total_str} | "
                f"Speed: {speed:.1f} iter/s | "
                f"Peak Mem: {peak_mem / 1024 / 1024:.2f} MB"
            )

    def skip(self) -> None:
        self.skipped += 1

    def summarize(self, top_score: float) -> None:
        """Prints the final summary block."""
        elapsed = time.time() - self.start_time
        current_mem, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        logger.info("\n" + "="*50)
        logger.info("EXECUTION SUMMARY")
        logger.info("="*50)
        logger.info(f"Time Elapsed   : {elapsed:.2f} seconds")
        logger.info(f"Peak Memory    : {peak_mem / 1024 / 1024:.2f} MB")
        logger.info(f"Total Processed: {self.processed}")
        logger.info(f"Total Skipped  : {self.skipped}")
        logger.info(f"Top Score      : {top_score:.2f}")
        logger.info("="*50 + "\n")
