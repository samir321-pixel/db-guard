from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseAdapters(ABC):

    @abstractmethod
    def get_adapter(self, db_config: Dict[str, Any]) -> Any:
        pass