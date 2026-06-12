"""PostgreSQL connection management."""
from contextlib import contextmanager
from typing import Any, Generator

import psycopg2
from psycopg2.extras import RealDictCursor


class PostgreSQLConnectionError(Exception):
    """Raised when PostgreSQL connection fails."""
    pass


@contextmanager
def create_postgres_connection(
    host: str,
    port: int,
    database: str,
    user: str,
    password: str,
) -> Generator[Any, None, None]:
    """
    Create a context-managed PostgreSQL connection.

    Args:
        host: Database host
        port: Database port
        database: Database name
        user: Database user
        password: Database password

    Yields:
        psycopg2 connection object

    Raises:
        PostgreSQLConnectionError: If connection fails
    """
    conn = None
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password,
            cursor_factory=RealDictCursor,
        )
        yield conn
    except psycopg2.Error as e:
        raise PostgreSQLConnectionError(
            f"Failed to connect to PostgreSQL at {host}:{port}: {e}"
        ) from e
    finally:
        if conn is not None:
            conn.close()

