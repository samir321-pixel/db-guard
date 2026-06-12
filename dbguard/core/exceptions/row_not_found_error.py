from .base_guard_exception import BaseGuardException

class RowNotFoundError(BaseGuardException):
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
