from typing import Any, Dict
from dbguard.config_loader.error_codes import ConfigLoadErrorCode
from dbguard.config_loader.strategies import PostgresConfigLoader, SQLiteConfigLoader
from dbguard.databases.enums.database_type import DatabaseType


class ConfigValidator:
    def __init__(self) -> None:
        self._strategies = {
            DatabaseType.POSTGRESQL.value: PostgresConfigLoader(),
            DatabaseType.SQLITE3.value: SQLiteConfigLoader(),
        }

    def validate(self, config: Dict[str, Any]) -> None:
        """Centralized validation for all config fields."""
        # 1. Mode Validation
        mode = config.get("mode")
        if mode is None:
            raise ConfigLoadErrorCode("Missing required field 'mode' in .db_guard file.")

        # 2. Application Validation
        application = config.get("application")
        if application is None:
            raise ConfigLoadErrorCode("Missing required field 'application' in .db_guard file.")

        if str(application) != "Django":  # Assuming DEFAULT_APPLICATION
            raise ConfigLoadErrorCode(f"Unsupported application '{application}'.")

        # 3. Database Validation
        db_config = config.get("database", {})
        if not db_config:
            raise ConfigLoadErrorCode("Missing required field 'database' in .db_guard file.")

        db_type = db_config.get("type", "postgresql")
        strategy = self._strategies.get(db_type)

        if not strategy:
            raise ConfigLoadErrorCode(f"No config strategy for: {db_type}")

        strategy.validate(db_config)