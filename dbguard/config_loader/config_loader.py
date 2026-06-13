"""Module for loading and validating configuration."""

import json
from typing import TYPE_CHECKING, Any, Dict

from dbguard.config_loader import PostgresConfigLoader, SQLiteConfigLoader
from dbguard.config_loader.config_validator import ConfigValidator
from dbguard.config_loader.error_codes import ConfigLoadErrorCode

if TYPE_CHECKING:
    from dbguard.config_loader.strategies.base_config_loader import BaseConfigLoader

DEFAULT_CONFIG_PATH = ".db_guard"


class ConfigLoader:
    """
    Loads and provides access to the application's configuration.

    This class is responsible for loading configuration from a specified
    path, validating it, and providing methods to retrieve different parts
    of the configuration such as mode, application name, and database details.
    """

    def __init__(self, config_path: str = DEFAULT_CONFIG_PATH) -> None:
        """
        Initializes the ConfigLoader.

        Args:
            config_path: The path to the configuration file. Defaults to ".db_guard".
        """
        self.config_path = config_path
        self.config = self._load_config()
        self.validator = ConfigValidator(self.config)
        self.validator.validate()
        self.db_strategy = self._get_db_strategy()

    def _load_config(self) -> Dict[str, Any]:
        """
        Loads the configuration from the specified file path.

        Returns:
            A dictionary containing the configuration.

        Raises:
            ConfigLoadErrorCode: If the configuration file is not found or is invalid JSON.
        """
        try:
            with open(self.config_path, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            raise ConfigLoadErrorCode(
                f"Configuration file not found at {self.config_path}"
            )
        except json.JSONDecodeError:
            raise ConfigLoadErrorCode(
                f"Configuration file at {self.config_path} is not valid JSON."
            )

    def _get_db_strategy(self) -> "BaseConfigLoader":
        """
        Determines and returns the appropriate database configuration strategy.

        Returns:
            An instance of a BaseConfigLoader subclass for the detected database type.

        Raises:
            ConfigLoadErrorCode: If the database type in the configuration is unsupported.
        """
        db_type = self.config.get("db_type")
        if db_type == "postgres":
            return PostgresConfigLoader()
        elif db_type == "sqlite":
            return SQLiteConfigLoader()
        else:
            raise ConfigLoadErrorCode(f"Unsupported database type: {db_type}")

    def get_mode(self) -> str:
        """
        Retrieves the application's operating mode.

        Returns:
            A string representing the application mode (e.g., "STRICT", "LAX").
        """
        return self.config.get("mode", "STRICT")  # Default to STRICT mode

    def get_application(self) -> str:
        """
        Retrieves the application's name.

        Returns:
            A string representing the application name.
        """
        return self.config["application"]

    def get_database_config(self) -> Dict[str, Any]:
        """
        Retrieves the database configuration section.

        Returns:
            A dictionary containing the database connection details.
        """
        return self.config["database"]

    def get_config(self) -> Dict[str, Any]:
        """
        Retrieves the entire configuration dictionary.

        Returns:
            The complete configuration dictionary.
        """
        return self.config

    def validate(self) -> None:
        """
        Validates the loaded configuration using the configured strategy.
        This method ensures that the database-specific configuration is valid.
        """
        self.db_strategy.validate(self.get_database_config())
