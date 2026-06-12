"""Core state validation logic for DBGuard."""
import logging
from typing import Any, Dict

from .exception import StateMismatchError

logger = logging.getLogger(__name__)


class StateValidator:
    """Validates database state against expected state."""

    @staticmethod
    def validate(
        expected_state: Dict[str, Any],
        actual_state: Dict[str, Any],
        mode: str = "STRICT",
        table_name: str | None = None,
        primary_key_value: Any | None = None,
    ) -> bool:
        """
        Validate actual state matches expected state.

        Args:
            expected_state: Dictionary of expected field values
            actual_state: Dictionary of actual field values from database
            mode: "STRICT" to raise error, "WARN" to log warning
            table_name: Optional table name for error context
            primary_key_value: Optional primary key value for error context

        Returns:
            True if validation passes

        Raises:
            StateMismatchError: If validation fails in STRICT mode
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
        table_name: str | None = None,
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

