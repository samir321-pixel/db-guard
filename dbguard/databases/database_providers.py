"""Module for managing and providing database executors."""

from typing import TYPE_CHECKING, Any, Dict

from dbguard.common.enums import DatabaseType
from dbguard.databases.adapters import PostgresqlAdapter, SQLiteAdapter

if TYPE_CHECKING:
    from dbguard.databases.adapters.base_adapters import BaseAdapters


class DatabaseProvider:
    """Class for managing and providing database adapters."""

    _registry: Dict[DatabaseType, "BaseAdapters"] = {}

    @classmethod
    def register(cls, db_type: DatabaseType, provider: "BaseAdapters") -> None:
        """Register a database adapter."""
        cls._registry[db_type] = provider

    @classmethod
    def get_executor(cls, db_config: Dict[str, Any]) -> Any:
        """Return database executor for given database type."""
        db_type = DatabaseType(db_config.get("type"))
        provider = cls._registry.get(db_type)
        if not provider:
            raise ValueError(f"No provider registered for: {db_type}")
        return provider.get_adapter(db_config)


# Registration
DatabaseProvider.register(DatabaseType.SQLITE3, SQLiteAdapter())
DatabaseProvider.register(DatabaseType.POSTGRESQL, PostgresqlAdapter())
