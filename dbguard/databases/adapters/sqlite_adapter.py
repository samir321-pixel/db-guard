import sqlite3
from typing import Dict, Any
from .base_adapters import BaseAdapters
from dbguard.databases.executors.sqlite import SQLite3Executor



class SQLiteAdapter(BaseAdapters):

    def get_adapter(self, db_config: Dict[str, Any]) -> SQLite3Executor:
        conn = sqlite3.connect(db_config["path"])
        conn.row_factory = sqlite3.Row
        return SQLite3Executor(conn)