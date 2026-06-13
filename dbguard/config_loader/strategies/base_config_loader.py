"""Base module for configuration loading strategies."""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseConfigLoader(ABC):
    """
    Abstract base class for database-specific configuration loaders.

    Subclasses must implement the `validate` method to provide logic for
    validating the database connection details specific to their database type.
    """

    @abstractmethod
    def validate(self, config: Dict[str, Any]) -> None:
        """
        Validates the database-specific configuration.

        Args:
            config: A dictionary containing the database configuration.

        Raises:
            ConfigLoadErrorCode: If the configuration is invalid.
        """
        pass
