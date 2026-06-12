"""Base interface for framework integrations."""
from abc import ABC, abstractmethod


class FrameworkIntegration(ABC):
    """Abstract base for framework-specific integrations."""

    @abstractmethod
    def get_dbguard_mode(self) -> str:
        pass
