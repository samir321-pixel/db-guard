from typing import Any, Dict

from django.conf import settings

from .error_codes import IntegrationError
from .base_framework_integration import FrameworkIntegration


class DjangoIntegration(FrameworkIntegration):
    """DBGuard integration with Django framework."""

    def get_database_config(self, connection_alias: str = "default") -> Dict[str, Any]:
        try:
            db_config = settings.DATABASES.get(connection_alias)
            if not db_config:
                raise IntegrationError(
                    f"Database connection '{connection_alias}' not found in Django settings"
                )
            engine = db_config.get("ENGINE", "")
            if "postgresql" in engine:
                return {
                    "type": "postgresql",
                    "host": db_config.get("HOST", "localhost"),
                    "port": int(db_config.get("PORT", 5432)),
                    "database": db_config.get("NAME"),
                    "user": db_config.get("USER"),
                    "password": db_config.get("PASSWORD", ""),
                }
            elif "sqlite3" in engine:
                return {
                    "type": "sqlite3",
                    "path": db_config.get("NAME"),
                }
            else:
                raise IntegrationError(
                    f"unsupported engine: {engine}."
                )
        except IntegrationError:
            raise
        except Exception as e:
            raise IntegrationError(
                f"Failed to extract database config from Django: {e}"
            ) from e

    def get_dbguard_mode(self) -> str:
        """
        Get DBGuard mode from Django settings.

        Returns:
            "STRICT" or "WARN"
        """
        mode = getattr(settings, "DBGUARD_MODE", "STRICT")

        if mode not in ("STRICT", "WARN"):
            raise IntegrationError(
                f"Invalid DBGUARD_MODE setting: {mode}. Must be STRICT or WARN."
            )

        return mode

