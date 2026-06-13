"""SQLite database adapter."""

import sqlite3
from typing import Any, Dict

from dbguard.databases.executors.sqlite import SQLite3Executor

from .base_adapters import BaseAdapters


class SQLiteAdapter(BaseAdapters):
    """
    Adapter for connecting to and executing commands on an SQLite database.

    This class handles the creation of an SQLite database connection
    and returns an executor for interacting with the database file.
    """

    def get_adapter(self, db_config: Dict[str, Any]) -> SQLite3Executor:
        """
        Connects to an SQLite database file and returns an initialized executor.

        Args:
            db_config: A dictionary containing SQLite connection details,
                       expected to have a 'path' key for the database file.

        Returns:
            An initialized SQLite3Executor instance.

        Raises:
            ConnectionError: If unable to connect to the SQLite database.
        """
        db_path = db_config.get("path")
        if not db_path:
            raise ConnectionError(
                "SQLite database path is not specified in the configuration."
            )

        try:
            connection = sqlite3.connect(db_path)
            return SQLite3Executor(connection=connection)
        except sqlite3.Error as e:
            raise ConnectionError(
                f"Failed to connect to SQLite database at {db_path}: {e}"
            )
