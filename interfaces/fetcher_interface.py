from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from models.nft import NFTMetadata
from models.collection import CollectionMetadata


class INFTFetcher(ABC):
    """
    Abstract interface for all NFT metadata fetchers.
    Follows the Interface Segregation Principle (ISP) and
    Dependency Inversion Principle (DIP).
    """

    @abstractmethod
    def fetch_collection_info(self, collection_id: str) -> CollectionMetadata:
        """Fetch high-level collection metadata."""
        pass

    @abstractmethod
    def fetch_nfts_by_collection(
        self,
        collection_id: str,
        limit: int = 50,
        next_cursor: Optional[str] = None,
    ) -> Tuple[List[NFTMetadata], Optional[str]]:
        """
        Fetch a paginated list of NFTs for a collection.
        Returns a tuple of (list_of_nfts, next_page_cursor).
        """
        pass
