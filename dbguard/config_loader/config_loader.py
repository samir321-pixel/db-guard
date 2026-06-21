"""This module is used to load the database-specific configuration."""

import json
from typing import TYPE_CHECKING, Any, Dict

from dbguard.common.enums import DatabaseType
from dbguard.config_loader.config_validator import ConfigValidator
from dbguard.config_loader.error_codes import ConfigLoadErrorCode
from dbguard.config_loader.strategies import PostgresConfigLoader, SQLiteConfigLoader

if TYPE_CHECKING:
    from dbguard.config_loader.strategies.base_config_loader import BaseConfigLoader


class ConfigLoader:
    """This class is used to load the database-specific configuration."""

    def __init__(self, config_path: str = ".db_guard") -> None:
        """Initialize the ConfigLoader."""
        self.config_path = config_path
        self.config = self._load_config()
        self.validator = ConfigValidator(self.config)
        self.validator.validate()
        self.db_strategy = self._get_db_strategy()
        self.config_loader_strategy_registry: Dict[
            DatabaseType, type["BaseConfigLoader"]
        ] = {
            DatabaseType.POSTGRESQL: PostgresConfigLoader,
            DatabaseType.SQLITE3: SQLiteConfigLoader,
        }

    def _load_config(self) -> Dict[str, Any]:
        """Load the database configuration."""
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
        """Get the database strategy."""
        db_config = self.config.get("database", {})
        db_type_str = db_config.get("type")

        try:
            db_type_enum = DatabaseType(db_type_str)
        except ValueError:
            raise ConfigLoadErrorCode(
                f"Unsupported database type string: {db_type_str}"
            )

        loader_class = self.config_loader_strategy_registry.get(db_type_enum)
        if not loader_class:
            raise ConfigLoadErrorCode(
                f"No configuration loader registered for database type: {db_type_enum}"
            )

        return loader_class()

    def get_mode(self) -> str:
        """Get the database mode."""
        return self.config.get("mode", "STRICT")

    def get_database_config(self) -> Dict[str, Any]:
        """Return the database-specific configuration."""
        return self.config.get("database", {})

    def validate(self) -> None:
        """Validate the database-specific configuration."""
        self.db_strategy.validate(self.get_database_config())
