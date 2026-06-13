"""PostgreSQL specific configuration loading strategy."""

from typing import Any, Dict

from dbguard.config_loader.error_codes import ConfigLoadErrorCode

from .base_config_loader import BaseConfigLoader


class PostgresConfigLoader(BaseConfigLoader):
    """
    Handles validation for PostgreSQL database configuration.

    Ensures that all necessary parameters for connecting to a PostgreSQL
    database are present in the configuration dictionary.
    """

    def validate(self, config: Dict[str, Any]) -> None:
        """
        Validates the PostgreSQL database configuration.

        Checks for the presence of 'user', 'password', 'host', 'port', and 'database' keys.

        Args:
            config: A dictionary containing the PostgreSQL database configuration.

        Raises:
            ConfigLoadErrorCode: If any of the required keys are missing.
        """
        required_keys = ["user", "password", "host", "port", "database"]
        for key in required_keys:
            if key not in config:
                raise ConfigLoadErrorCode(f"Missing '{key}' for PostgreSQL database.")
