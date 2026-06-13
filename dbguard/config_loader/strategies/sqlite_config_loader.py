"""SQLite specific configuration loading strategy."""

from typing import Any, Dict

from dbguard.config_loader.error_codes import ConfigLoadErrorCode

from .base_config_loader import BaseConfigLoader


class SQLiteConfigLoader(BaseConfigLoader):
    """
    Handles validation for SQLite database configuration.

    Ensures that the 'path' parameter, which is essential for SQLite,
    is present in the configuration dictionary.
    """

    def validate(self, config: Dict[str, Any]) -> None:
        """
        Validates the SQLite database configuration.

        Checks for the presence of the 'path' key.

        Args:
            config: A dictionary containing the SQLite database configuration.

        Raises:
            ConfigLoadErrorCode: If the 'path' key is missing.
        """
        if "path" not in config:
            raise ConfigLoadErrorCode("Missing 'path' for SQLite3 database.")
