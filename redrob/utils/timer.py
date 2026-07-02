"""
Performance timer utilities.

Provides decorators and context managers for measuring execution time
of stages and functions.
"""

import time
import functools
from typing import Any, Callable, TypeVar, cast
from types import TracebackType
from typing import Optional, Type

from redrob.core.logger import logger

F = TypeVar('F', bound=Callable[..., Any])

def timer(stage_name: Optional[str] = None) -> Callable[[F], F]:
    """
    Decorator to measure and log the execution time of a function.
    
    Args:
        stage_name: Optional name for the stage. If not provided, uses the function's name.
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            name = stage_name or func.__name__
            start_time = time.perf_counter()
            logger.debug(f"Stage '{name}' started.")
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                end_time = time.perf_counter()
                elapsed = end_time - start_time
                logger.debug(f"Stage '{name}' completed in {elapsed:.4f} seconds.")
        return cast(F, wrapper)
    return decorator

class TimerContext:
    """
    Context manager to measure and log the execution time of a block of code.
    
    Usage:
        with TimerContext("Data Loading"):
            load_data()
    """
    def __init__(self, stage_name: str) -> None:
        self.stage_name = stage_name
        self.start_time: float = 0.0

    def __enter__(self) -> 'TimerContext':
        self.start_time = time.perf_counter()
        logger.debug(f"Stage '{self.stage_name}' started.")
        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType]
    ) -> None:
        end_time = time.perf_counter()
        elapsed = end_time - self.start_time
        if exc_type:
            logger.error(f"Stage '{self.stage_name}' failed after {elapsed:.4f} seconds.")
        else:
            logger.debug(f"Stage '{self.stage_name}' completed in {elapsed:.4f} seconds.")
