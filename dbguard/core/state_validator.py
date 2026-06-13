"""Module for validating the state of database rows."""

import logging
from typing import Any, Dict

from dbguard.core.exceptions.state_mismatch_error import StateMismatchError

logger = logging.getLogger(__name__)


class StateValidator:
    """
    Provides functionality to validate the state of a database row against an expected state.

    This class compares the actual data retrieved from a database row with a predefined
    expected state, considering the application's operating mode (e.g., STRICT, LAX).
    """

    @staticmethod
    def validate(
        expected_state: Dict[str, Any],
        actual_state: Dict[str, Any],
        table_name: str,
        primary_key_value: Any,
        mode: str = "STRICT",
    ) -> bool:
        """
        Validates the actual state of a row against the expected state.

        Args:
            expected_state: A dictionary representing the expected state of the row.
            actual_state: A dictionary representing the actual state of the row fetched from the database.
            table_name: The name of the table the row belongs to.
            primary_key_value: The primary key value of the row.
            mode: The operating mode ("STRICT" or "LAX").

        Returns:
            True if the actual state matches the expected state according to the mode, False otherwise.

        Raises:
            ValueError: If the operating mode is not recognized.
        """
        differences = StateValidator._find_differences(expected_state, actual_state)
        if not differences:
            return True
        error_message = StateValidator._format_error_message(
            differences, table_name, primary_key_value
        )
        if mode == "STRICT":
            raise StateMismatchError(
                message=error_message,
                differences=differences,
                table_name=table_name,
                primary_key_value=primary_key_value,
            )
        else:
            logger.warning(error_message)
            return False

    @staticmethod
    def _find_differences(
        expected: Dict[str, Any],
        actual: Dict[str, Any],
    ) -> Dict[str, Dict[str, Any]]:
        """
        Find differences between expected and actual state.

        Args:
            expected: Expected state dictionary
            actual: Actual state dictionary

        Returns:
            Dictionary mapping field names to {expected, actual} values
        """
        differences: Dict[str, Dict[str, Any]] = {}

        for key, expected_value in expected.items():
            actual_value = actual.get(key)
            if actual_value != expected_value:
                differences[key] = {
                    "expected": expected_value,
                    "actual": actual_value,
                }

        return differences

    @staticmethod
    def _format_error_message(
        differences: Dict[str, Dict[str, Any]],
        table_name: str,
        primary_key_value: Any | None = None,
    ) -> str:
        """
        Format detailed error message.

        Args:
            differences: Dictionary of differences
            table_name: Optional table name
            primary_key_value: Optional primary key value

        Returns:
            Formatted error message string
        """
        context = []
        if table_name:
            context.append(f"Table: {table_name}")
        if primary_key_value is not None:
            context.append(f"PK: {primary_key_value}")

        context_str = " | ".join(context)
        context_suffix = f" [{context_str}]" if context_str else ""

        diff_details = "\n".join(
            [
                f"  {field}: expected={diff['expected']}, actual={diff['actual']}"
                for field, diff in differences.items()
            ]
        )

        return (
            f"🛡️  DBGuard State Mismatch Detected{context_suffix}\n"
            f"Mismatched fields:\n{diff_details}"
        )
