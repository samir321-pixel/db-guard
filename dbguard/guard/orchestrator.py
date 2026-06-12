"""Main DBGuard orchestrator class."""
from typing import Any, Dict

from dbguard.databases import DatabaseProvider
from dbguard.config_loader import ConfigLoader
from dbguard.core import StateValidator, RowNotFoundError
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
        self.db_config = self.config_loader.get_database_config()
        self.mode = self.config_loader.get_mode()

    def verify_state_after_save(self, table_name: str, pk_col: str, pk_val: Any, expected: Dict[str, Any]) -> bool:
        executor = DatabaseProvider.get_executor(self.db_config)
        try:
            actual_row = executor.fetch_row_by_primary_key(table_name, pk_col, pk_val)
            if actual_row is None:
                if self.mode == "STRICT":
                    raise RowNotFoundError(f"Row not found in {table_name}", table_name=table_name)
                return False
            return StateValidator.validate(expected, actual_row, table_name, pk_val, self.mode)
        finally:
            executor.close()