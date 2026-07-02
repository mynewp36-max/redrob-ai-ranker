"""
System-wide constants.
"""

from enum import Enum

class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "PRODUCTION"
    TEST = "test"

class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

# Default configuration paths
DEFAULT_CONFIG_PATH = "config.yaml"
