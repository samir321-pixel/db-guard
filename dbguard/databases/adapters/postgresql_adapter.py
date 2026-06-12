import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Any, Dict
from databases.executors.postgres import PostgreSQLExecutor
from dbguard.databases.error_codes import ExecutorError
from .base_adapters import BaseAdapters

class PostgresqlAdapter(BaseAdapters):
    def get_adapter(self, db_config: Dict[str, Any]) -> PostgreSQLExecutor:
        """Connects to Postgres and returns an initialized executor."""
        try:
            # Extract parameters, stripping 'type'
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