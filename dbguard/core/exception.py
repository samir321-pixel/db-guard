# dbguard/core/exceptions.py
"""Custom exceptions for DBGuard."""
from typing import Dict, Any


class DBGuardException(Exception):
    """Base exception for all DBGuard errors."""
    pass


class StateMismatchError(DBGuardException):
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


class RowNotFoundError(DBGuardException):
    """Raised when expected row doesn't exist in database."""

    def __init__(
        self,
        message: str,
        table_name: str | None = None,
        primary_key_column: str | None = None,
        primary_key_value: Any | None = None,
    ) -> None:
        """
        Initialize RowNotFoundError.

        Args:
            message: Error description
            table_name: Name of the table
            primary_key_column: Primary key column name
            primary_key_value: Primary key value
        """
        super().__init__(message)
        self.table_name = table_name
        self.primary_key_column = primary_key_column
        self.primary_key_value = primary_key_value


class ConfigurationError(DBGuardException):
    """Raised when DBGuard configuration is invalid or missing."""
    pass

