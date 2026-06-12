from typing import Any, Dict
from dbguard.config_loader.error_codes import ConfigLoadErrorCode
from .base_config_loader import BaseConfigLoader

class PostgresConfigLoader(BaseConfigLoader):
    def validate(self, config: Dict[str, Any]) -> None:
        required = ["host", "port", "name", "user", "password"]
        missing = [f for f in required if f not in config]
        if missing:
            raise ConfigLoadErrorCode(f"Missing PostgreSQL fields: {', '.join(missing)}")
        if not isinstance(config.get("port"), int):
            raise ConfigLoadErrorCode("Database port must be an integer.")