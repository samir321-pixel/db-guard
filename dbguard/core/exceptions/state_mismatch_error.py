"""Custom exceptions for DBGuard."""
from typing import Dict, Any

from .base_guard_exception import BaseGuardException


class StateMismatchError(BaseGuardException):
    """Raised when actual DB state doesn't match expected state."""

    def __init__(
        self,
        message: str,
        differences: Dict[str, Any] | None = None,
        table_name: str | None = None,
        primary_key_value: Any | None = None,
    ) -> None:
        """
        Initialize StateMismatchError.

        Args:
            message: Error description
            differences: Dictionary of mismatched fields
            table_name: Name of the affected table
            primary_key_value: Primary key value of the affected row
        """
        super().__init__(message)
        self.differences = differences or {}
        self.table_name = table_name
        self.primary_key_value = primary_key_value




