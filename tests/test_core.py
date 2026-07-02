"""
Core test cases.
"""

from redrob.core.registry import Registry, ComponentRegistrationError
from redrob.config.manager import config
import pytest

def test_config_loads_defaults() -> None:
    # Test that config defaults or env vars fallbacks work
    env = config.get("app.env", "unknown")
    assert env == "test"

def test_registry_registration() -> None:
    registry = Registry("test")
    
    @registry.register("component_a")
    class ComponentA:
        pass
        
    assert "component_a" in registry
    assert registry.get("component_a") == ComponentA

def test_registry_duplicate_registration() -> None:
    registry = Registry("test")
    
    @registry.register("component_b")
    class ComponentB:
        pass
        
    with pytest.raises(ComponentRegistrationError):
        @registry.register("component_b")
        class DuplicateComponentB:
            pass
