"""Abstract database executor interface."""
from abc import ABC, abstractmethod

from typing import Any, Dict, Optional


class BaseDatabaseExecutorStrategy(ABC):
    """Base strategy class for database interactions."""

    @abstractmethod
    def fetch_row_by_primary_key(
        self, table_name: str, primary_key_column: str, primary_key_value: Any
    ) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def close(self) -> None:
        pass
