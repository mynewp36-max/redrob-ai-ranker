"""
Test configuration and fixtures.
"""

import pytest
import os

@pytest.fixture(autouse=True)
def setup_test_env() -> None:
    """Ensure tests run with a test environment configuration."""
    os.environ["APP_ENV"] = "test"
    os.environ["LOG_LEVEL"] = "DEBUG"
