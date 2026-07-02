"""
Base registry pattern for dynamic component registration.
"""

from typing import Dict, Type, Any, Callable
from redrob.core.exceptions import ComponentRegistrationError

class Registry:
    """
    A generic registry for mapping names to component classes or factories.
    """
    def __init__(self, name: str) -> None:
        self.name = name
        self._registry: Dict[str, Any] = {}

    def register(self, name: str) -> Callable:
        """
        Decorator to register a component.
        """
        def wrapper(component: Any) -> Any:
            if name in self._registry:
                raise ComponentRegistrationError(
                    f"Component '{name}' is already registered in '{self.name}' registry."
                )
            self._registry[name] = component
            return component
        return wrapper

    def get(self, name: str) -> Any:
        """
        Retrieve a component by name.
        """
        if name not in self._registry:
            raise ComponentRegistrationError(
                f"Component '{name}' not found in '{self.name}' registry."
            )
        return self._registry[name]

    def __contains__(self, name: str) -> bool:
        return name in self._registry

# Example registry for future use (e.g. ranking strategies)
ranker_registry = Registry("ranker")
