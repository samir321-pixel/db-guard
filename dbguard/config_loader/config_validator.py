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
        """Initialize the ConfigValidator."""
        self.config = config

    def validate(self) -> None:
        """
        Validate the entire configuration dictionary.

        Raises:
            ConfigLoadErrorCode: If the configuration is missing essential keys
                                 like 'type', 'database', or 'mode'.
        """
        if "database" not in self.config:
            raise ConfigLoadErrorCode("Missing 'database' in configuration.")
        if "type" not in self.config.get("database"):
            raise ConfigLoadErrorCode("Missing 'type' in configuration.")
        if "mode" not in self.config:
            raise ConfigLoadErrorCode("Missing 'mode' in configuration.")
