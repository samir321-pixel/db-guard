"""SQLite database executor implementation."""

import sqlite3
from typing import Any, Dict, Optional

from dbguard.databases.error_codes import ExecutorError
from dbguard.databases.executors.base_database_executor import (
    BaseDatabaseExecutorStrategy,
)


class SQLite3Executor(BaseDatabaseExecutorStrategy):
    """This class implements SQLite3 database executor strategy."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        """Initialize the SQLite database executor."""
        self.connection = connection

    def fetch_row_by_primary_key(
        self, table_name: str, primary_key_column: str, primary_key_value: Any
    ) -> Optional[Dict[str, Any]]:
        """Fetch row by primary key."""
        try:
            self.connection.row_factory = sqlite3.Row
            cursor = self.connection.cursor()
            query = f"SELECT * FROM {table_name} WHERE {primary_key_column} = ?"
            cursor.execute(query, (primary_key_value,))
            row = cursor.fetchone()
            return dict(row) if row else None
        except Exception as e:
            raise ExecutorError(f"Failed to fetch row from {table_name}: {e}")

    def close(self) -> None:
        """Close the SQLite database executor."""
        self.connection.close()
