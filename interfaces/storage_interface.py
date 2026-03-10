from abc import ABC, abstractmethod
from models.collection import CollectionMetadata


class IStorageHandler(ABC):
    """
    Abstract interface for storage backends.
    Follows the Open/Closed Principle — new storage types
    can be added without modifying existing code.
    """

    @abstractmethod
    def save(self, data: CollectionMetadata, filename: str) -> str:
        """
        Persist collection metadata.
        Returns the filepath where data was saved.
        """
        pass
