"""Main DBGuard orchestrator class."""
from typing import Any, Dict

from dbguard.databases.enums import DatabaseType
from dbguard.databases.executors import SQLite3Executor, PostgreSQLExecutor
from dbguard.config_loader import ConfigLoader
from dbguard.core import StateValidator, RowNotFoundError
from dbguard.databases.executors.postgres import create_postgres_connection
from dbguard.databases.executors.sqlite.connection import create_sqlite_connection

from dbguard.integrations import FrameworkIntegration


class DBGuard:

    def __init__(
        self,
        integration: FrameworkIntegration,
        config_path: str = ".db_guard",
    ) -> None:
        self.integration = integration
        self.config_loader = ConfigLoader(config_path)
        self.config_loader.validate()
        self.mode = self.config_loader.get_mode()
        self.application = self.config_loader.get_application()
        self._config = self.config_loader.get_config()

    def verify_state_after_save(
        self,
        table_name: str,
        primary_key_column: str,
        primary_key_value: Any,
        expected_state: Dict[str, Any],
        database_alias: str = "default",
    ) -> bool:
        db_config = self.integration.get_database_config(database_alias)
        db_type = DatabaseType(db_config.get("type", "postgresql"))

        if db_type == DatabaseType.POSTGRESQL:
            with create_postgres_connection(**db_config) as conn:
                executor = PostgreSQLExecutor(conn)
                actual_row = executor.fetch_row_by_primary_key(table_name, primary_key_column, primary_key_value)
        elif db_type == DatabaseType.SQLITE3:
            with create_sqlite_connection(db_config["path"]) as conn:
                executor = SQLite3Executor(conn)
                actual_row = executor.fetch_row_by_primary_key(table_name, primary_key_column, primary_key_value)
        else:
            raise ValueError(f"Unsupported database type: {db_type}")

        if actual_row is None:
            if self.mode == "STRICT":
                raise RowNotFoundError(
                    message=f"Row not found in {table_name}",
                    table_name=table_name,
                    primary_key_column=primary_key_column,
                    primary_key_value=primary_key_value,
                )
            return False

        return StateValidator.validate(expected_state, actual_row, self.mode, table_name, primary_key_value)

    def get_mode(self) -> str:
        """Get current operation mode."""
        return self.mode

    def get_application(self) -> str:
        """Get supported application type."""
        return self.application

