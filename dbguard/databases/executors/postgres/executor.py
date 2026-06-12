from typing import Any, Dict, Optional
from psycopg2 import sql
from dbguard.databases.database_error_codes import ExecutorError
from dbguard.databases.executors.base_database_executor_strategy import BaseDatabaseExecutorStrategy

class PostgreSQLExecutor(BaseDatabaseExecutorStrategy):
    def __init__(self, connection: Any) -> None:
        self.connection = connection

    def fetch_row_by_primary_key(
        self, table_name: str, primary_key_column: str, primary_key_value: Any
    ) -> Optional[Dict[str, Any]]:
        try:
            with self.connection.cursor() as cursor:
                query = sql.SQL("SELECT * FROM {table} WHERE {pk_col} = %s").format(
                    table=sql.Identifier(table_name),
                    pk_col=sql.Identifier(primary_key_column),
                )
                cursor.execute(query, [primary_key_value])
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            raise ExecutorError(f"Failed to fetch row from {table_name}: {e}")

    def close(self) -> None:
        if self.connection:
            self.connection.close()