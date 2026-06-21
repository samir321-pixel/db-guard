"""This module provides adapter for connecting to and executing commands on a PostgreSQL database."""

from typing import Any, Dict

import psycopg2
from psycopg2.extras import RealDictCursor

from dbguard.databases.error_codes import ExecutorError
from dbguard.databases.executors.postgres import PostgreSQLExecutor

from .base_adapters import BaseAdapters


class PostgresqlAdapter(BaseAdapters):
    """
    Adapter for connecting to and executing commands on a PostgreSQL database.

    This class provides the necessary logic to establish a connection
    to a PostgreSQL database using provided credentials and configuration.
    """

    def get_adapter(self, db_config: Dict[str, Any]) -> PostgreSQLExecutor:
        """Connect to Postgres and returns an initialized executor."""
        try:
            params = {k: v for k, v in db_config.items() if k != "type"}
            conn = psycopg2.connect(
                host=params.get("host"),
                port=params.get("port"),
                database=params.get("name"),
                user=params.get("user"),
                password=params.get("password"),
                cursor_factory=RealDictCursor,
            )
            return PostgreSQLExecutor(conn)
        except psycopg2.Error as e:
            raise ExecutorError(f"Failed to connect to PostgreSQL: {e}") from e
