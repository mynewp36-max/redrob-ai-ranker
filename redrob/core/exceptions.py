"""
Centralized exception hierarchy.
"""

class RedrobError(Exception):
    """Base exception for all redrob-ai-ranker exceptions."""
    def __init__(self, message: str, *args: object) -> None:
        self.message = message
        super().__init__(message, *args)

class ConfigurationError(RedrobError):
    """Raised when there is an issue with the application configuration."""
    pass

class ComponentRegistrationError(RedrobError):
    """Raised when a component fails to register in the registry."""
    pass

class RankingError(RedrobError):
    """Base exception for ranking-related errors."""
    pass
