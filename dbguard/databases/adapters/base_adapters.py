"""Base module for database adapter interfaces."""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseAdapters(ABC):
    """
    Abstract base class for database adapters.

    Defines the interface that all database adapters must implement,
    including a method to get a specific database executor.
    """

    @abstractmethod
    def get_adapter(self, db_config: Dict[str, Any]) -> Any:
        """
        Gets the appropriate database adapter based on the configuration.

        Args:
            db_config: A dictionary containing the database connection details.

        Returns:
            An instance of a database executor suitable for the given configuration.

        Raises:
            NotImplementedError: If the subclass does not implement this method.
        """
        raise NotImplementedError
