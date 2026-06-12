import sqlite3
from contextlib import contextmanager
from typing import Dict, Any, Generator
from .base_adapters import BaseAdapters
from databases.executors.sqlite import SQLite3Executor

@contextmanager
def _create_sqlite_connection(database_path: str) -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

class SQLiteAdapter(BaseAdapters):

    def get_adapter(self, db_config: Dict[str, Any]) -> SQLite3Executor:
        conn = sqlite3.connect(db_config["path"])
        conn.row_factory = sqlite3.Row
        return SQLite3Executor(conn)