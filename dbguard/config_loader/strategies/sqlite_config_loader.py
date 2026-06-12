from typing import Any, Dict
from dbguard.config_loader.error_codes import ConfigLoadErrorCode
from .base_config_loader import BaseConfigLoader

class SQLiteConfigLoader(BaseConfigLoader):
    def validate(self, config: Dict[str, Any]) -> None:
        if "path" not in config:
            raise ConfigLoadErrorCode("Missing 'path' for SQLite3 database.")