"""This contains database type enums."""

from enum import Enum


class DatabaseType(Enum):
    """Enum class for the database type."""

    POSTGRESQL = "postgresql"
    SQLITE3 = "sqlite3"
