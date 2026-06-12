"""Base interface for framework integrations."""
from abc import ABC, abstractmethod
from typing import Any, Dict


class FrameworkIntegration(ABC):
    """Abstract base for framework-specific integrations."""

    @abstractmethod
    def get_database_config(self, connection_alias: str = "default") -> Dict[str, Any]:
        """
        Get database configuration from framework.

        Args:
            connection_alias: Database connection alias/name

        Returns:
            Dictionary with keys: host, port, database, user, password

        Raises:
            IntegrationError: If configuration cannot be retrieved
        """
        pass

    @abstractmethod
    def get_dbguard_mode(self) -> str:
        """
        Get DBGuard operation mode from framework configuration.

        Returns:
            "STRICT" or "WARN"

        Raises:
            IntegrationError: If mode cannot be determined
        """
        pass

    @abstractmethod
    def register_post_save_hook(self, callback: callable) -> None:
        """
        Register a callback to execute after database save operations.

        Args:
            callback: Callable to execute post-save

        Raises:
            IntegrationError: If hook registration fails
        """
        pass

