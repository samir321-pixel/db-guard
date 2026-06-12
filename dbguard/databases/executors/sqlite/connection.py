

import sqlite3
from contextlib import contextmanager
from typing import Generator

@contextmanager
def create_sqlite_connection(database_path: str) -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row  # Allows accessing columns by name
    try:
        yield conn
    finally:
        conn.close()