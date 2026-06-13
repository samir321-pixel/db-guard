"""Row not found error exception for dbguard."""

from typing import Any

from .base_guard_exception import BaseGuardException


class RowNotFoundError(BaseGuardException):
    """Exception raised when a row is not found in the database."""

    def __init__(
        self, message: str, table_name: str, primary_key_value: Any | None = None
    ) -> None:
        """
        Initializes the RowNotFoundError.

        Args:
            message: The error message.
            table_name: The name of the table where the row was not found.
            primary_key_value: The value of the primary key for the missing row.
        """
        self.table_name = table_name
        self.primary_key_value = primary_key_value
        super().__init__(message)
