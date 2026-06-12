from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseConfigLoader(ABC):
    @abstractmethod
    def validate(self, config: Dict[str, Any]) -> None:
        """Validate specific database configuration fields."""
        pass