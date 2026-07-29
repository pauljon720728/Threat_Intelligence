from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseCollector(ABC):
    @abstractmethod
    def fetch(self) -> List[Dict[str, Any]]:
        """
        Fetch raw data from the source.
        Should return a list of dictionaries, where each dict represents a single threat article/item.
        Required keys in the dict: title, url, raw_content, published_at.
        """
        pass

    @property
    @abstractmethod
    def source_name(self) -> str:
        pass
        
    @property
    @abstractmethod
    def source_type(self) -> str:
        pass
