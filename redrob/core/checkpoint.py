"""
Resumable Checkpoint Manager.
"""

import os
import json
import pickle
from typing import Optional, Tuple

from redrob.core.logger import logger
from redrob.core.top_k import TopKOptimizer

class CheckpointManager:
    """Manages saving and loading of the streaming state."""
    
    def __init__(self, checkpoint_path: str = ".ranking_checkpoint.pkl") -> None:
        self.checkpoint_path = checkpoint_path

    def save(self, current_index: int, top_k: TopKOptimizer) -> None:
        """Saves the current index and top_k heap to disk."""
        try:
            with open(self.checkpoint_path, "wb") as f:
                pickle.dump({"index": current_index, "top_k": top_k}, f)
            logger.debug(f"Saved checkpoint at index {current_index}.")
        except Exception as e:
            logger.error(f"Failed to save checkpoint: {e}")

    def load(self) -> Optional[Tuple[int, TopKOptimizer]]:
        """Loads the state from disk if a checkpoint exists."""
        if not os.path.exists(self.checkpoint_path):
            return None
            
        try:
            with open(self.checkpoint_path, "rb") as f:
                data = pickle.load(f)
            logger.info(f"Resuming from checkpoint at index {data['index']}.")
            return data["index"], data["top_k"]
        except Exception as e:
            logger.error(f"Failed to load checkpoint: {e}")
            return None

    def clear(self) -> None:
        """Removes the checkpoint file after a successful full run."""
        if os.path.exists(self.checkpoint_path):
            os.remove(self.checkpoint_path)
            logger.debug("Cleared checkpoint file.")
