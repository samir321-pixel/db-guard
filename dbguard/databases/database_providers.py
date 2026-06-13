"""Module for managing and providing database executors."""

from typing import TYPE_CHECKING, Any, Dict

from dbguard.databases.adapters import PostgresqlAdapter, SQLiteAdapter
from dbguard.databases.enums import DatabaseType

if TYPE_CHECKING:
    from dbguard.config_loader.strategies import (
        PostgresConfigLoader,
        SQLiteConfigLoader,
    )


class DatabaseProvider:
    _registry: Dict[DatabaseType, "BaseAdapters"] = {}

    @classmethod
    def register(cls, db_type: DatabaseType, provider: "BaseAdapters"):
        cls._registry[db_type] = provider

    @classmethod
    def get_executor(cls, db_config: Dict[str, Any]) -> Any:
        db_type = DatabaseType(db_config.get("type"))
        provider = cls._registry.get(db_type)
        if not provider:
            raise ValueError(f"No provider registered for: {db_type}")
        return provider.get_adapter(db_config)


# Registration
DatabaseProvider.register(DatabaseType.SQLITE3, SQLiteAdapter())
DatabaseProvider.register(DatabaseType.POSTGRESQL, PostgresqlAdapter())
