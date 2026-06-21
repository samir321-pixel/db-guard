"""This module contains the StateVerifier class."""

from typing import Any, Dict

from dbguard.config_loader import ConfigLoader
from dbguard.core.exceptions.row_not_found_error import RowNotFoundError
from dbguard.core.state_validator import StateValidator
from dbguard.databases import DatabaseProvider


class StateVerifier:
    """This class verifies the state of a given table."""

    def __init__(self, config_path: str = ".db_guard") -> None:
        """Initialize the StateVerifier class."""
        self.config_loader = ConfigLoader(config_path)
        self.config_loader.validate()
        self.db_config = self.config_loader.get_database_config()
        self.mode = self.config_loader.get_mode()

    def verify(
        self,
        table_name: str,
        primary_key_column: str,
        primary_key_value: Any,
        expected_state: Dict[str, Any],
    ) -> bool:
        """Verify the state of a given table."""
        executor = DatabaseProvider.get_executor(self.db_config)
        try:
            actual_row = executor.fetch_row_by_primary_key(
                table_name, primary_key_column, primary_key_value
            )
            if actual_row is None:
                if self.mode == "STRICT":
                    raise RowNotFoundError(
                        f"Row not found in {table_name}", table_name=table_name
                    )
                return False
            return StateValidator.validate(
                expected_state=expected_state,
                actual_state=actual_row,
                table_name=table_name,
                primary_key_value=primary_key_value,
                mode=self.mode,
            )
        finally:
            executor.close()
