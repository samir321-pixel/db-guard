import json
from pathlib import Path
from typing import Any, Dict
from dbguard.config_loader.error_codes import ConfigLoadErrorCode
from .config_validator import ConfigValidator

class ConfigLoader:
    DEFAULT_CONFIG_PATH: str = ".db_guard"

    def __init__(self, config_path: str = DEFAULT_CONFIG_PATH) -> None:
        self.config_path: Path = Path(config_path)
        self._config: Dict[str, Any]
        self._validator = ConfigValidator()

    def _load_config(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            raise ConfigLoadErrorCode(
                f"Configuration file '{self.config_path}' not found. "
                "Please create a .db_guard file."
            )

        try:
            with open(self.config_path, 'r') as f:
                self._config = json.load(f)
        except json.JSONDecodeError as e:
            raise ConfigLoadErrorCode(f"Invalid JSON: {e}")

        return self._config if self._config is not None else {}

    def validate(self) -> bool:
        """Triggers the full validation process."""
        self._load_config()
        self._validator.validate(self._config) # type: ignore
        return True

    def get_mode(self) -> str:
        return str(self._config.get("mode"))

    def get_application(self) -> str:
        return str(self._config.get("application"))

    def get_database_config(self) -> Dict[str, Any]:
        return self._config.get("database", {}) # type: ignore

    def get_config(self) -> Dict[str, Any]:
        return self._config.copy() # type: ignore