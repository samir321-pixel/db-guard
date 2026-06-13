"""Module for validating configuration structures."""

from typing import Any, Dict

from dbguard.config_loader.error_codes import ConfigLoadErrorCode


class ConfigValidator:
    """
    Validates the structure and content of the application configuration.

    This class provides methods to check if the configuration dictionary
    adheres to the expected schema, ensuring all necessary keys and value
    types are present.
    """

    def __init__(self, config: Dict[str, Any]) -> None:
        """Initializes the ConfigValidator."""
        self.config = config

    def validate(self) -> None:
        """
        Validates the entire configuration dictionary.

        Args:
            config: The configuration dictionary to validate.

        Raises:
            ConfigLoadErrorCode: If the configuration is missing essential keys
                                 like 'application', 'db_type', 'database', or 'mode'.
        """
        if "application" not in self.config:
            raise ConfigLoadErrorCode("Missing 'application' in configuration.")
        if "db_type" not in self.config:
            raise ConfigLoadErrorCode("Missing 'db_type' in configuration.")
        if "database" not in self.config:
            raise ConfigLoadErrorCode("Missing 'database' in configuration.")
        if "mode" not in self.config:
            raise ConfigLoadErrorCode("Missing 'mode' in configuration.")
