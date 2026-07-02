"""
Advanced YAML Configuration Manager.

Features:
- Singleton pattern
- Nested config access (dot notation)
- Pydantic-based validation
- Default values fallback
- Environment variable overrides
"""

import os
from typing import Any, Dict, Optional, Type, TypeVar
import yaml
from pydantic import BaseModel, ValidationError
from dotenv import load_dotenv

from redrob.core.exceptions import ConfigurationError
from redrob.core.constants import DEFAULT_CONFIG_PATH

T = TypeVar('T', bound=BaseModel)

class ConfigManager:
    """
    Advanced singleton configuration manager handling YAML loading,
    environment variable overrides, and Pydantic validation.
    """
    _instance: Optional['ConfigManager'] = None

    def __new__(cls, *args: Any, **kwargs: Any) -> 'ConfigManager':
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, config_path: str = DEFAULT_CONFIG_PATH) -> None:
        if self._initialized:
            return
        load_dotenv()  # Load .env file if present
        self.config_path = config_path
        self._config: Dict[str, Any] = {}
        self.load_config()
        self._initialized = True

    def load_config(self) -> None:
        """Loads configuration from YAML file into memory."""
        if os.path.exists(self.config_path):
            with open(self.config_path, "r", encoding="utf-8") as f:
                try:
                    self._config = yaml.safe_load(f) or {}
                except yaml.YAMLError as e:
                    raise ConfigurationError(f"Failed to parse config file '{self.config_path}': {e}")
        else:
            self._config = {}

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation (e.g., 'app.name').
        Checks environment variables first (e.g., APP_NAME).
        """
        env_key = key_path.replace(".", "_").upper()
        if env_key in os.environ:
            return os.environ[env_key]

        keys = key_path.split(".")
        current = self._config
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default
                
        return current

    def get_validated(self, key_path: str, schema: Type[T], default: Optional[Dict[str, Any]] = None) -> T:
        """
        Retrieves a configuration section and validates it against a Pydantic schema.
        
        Args:
            key_path: Dot notation path to the config section.
            schema: Pydantic BaseModel class for validation.
            default: Optional default dictionary to use if the section is missing.
            
        Returns:
            An instance of the validated Pydantic model.
            
        Raises:
            ConfigurationError: If validation fails.
        """
        data = self.get(key_path, default)
        if data is None:
            raise ConfigurationError(f"Missing required configuration section: '{key_path}'")
            
        try:
            return schema.model_validate(data)
        except ValidationError as e:
            raise ConfigurationError(f"Configuration validation failed for '{key_path}':\n{e}")

# Singleton instance
config = ConfigManager()
