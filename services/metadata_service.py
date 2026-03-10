import traceback
from typing import Optional
from interfaces.fetcher_interface import INFTFetcher
from interfaces.storage_interface import IStorageHandler
from models.collection import CollectionMetadata
from utils.logger import get_logger

logger = get_logger(__name__)


class NFTMetadataService:
    """
    Orchestrates NFT metadata fetching and storage.

    Dependency Inversion Principle: depends on abstract interfaces,
    not concrete implementations. Swap out any fetcher or storage
    handler without changing this class.
    """

    def __init__(self, fetcher: INFTFetcher, storage: IStorageHandler):
        self._fetcher = fetcher
        self._storage = storage

    def fetch_and_save(
        self,
        collection_id: str,
        max_nfts: int = 100,
        output_filename: Optional[str] = None,
    ) -> CollectionMetadata:
        """
        Fetch NFTs from a collection and persist to storage.

        Args:
            collection_id: Collection slug (OpenSea) or contract address (Alchemy/Moralis).
            max_nfts: Maximum number of NFTs to fetch.
            output_filename: Override the output filename (without extension).

        Returns:
            Populated CollectionMetadata instance.
        """
        logger.info(f"Starting fetch — collection: {collection_id}, max_nfts: {max_nfts}")

        try:
            collection = self._fetcher.fetch_collection_info(collection_id)
        except Exception:
            logger.error(
                f"[MetadataService] Could not retrieve collection info for '{collection_id}':\n"
                + traceback.format_exc()
            )
            raise

        logger.info(f"Collection: '{collection.name}' | Supply: {collection.total_supply}")

        all_nfts = []
        cursor = None
        page = 1

        while len(all_nfts) < max_nfts:
            remaining = max_nfts - len(all_nfts)
            try:
                nfts, cursor = self._fetcher.fetch_nfts_by_collection(
                    collection_id,
                    limit=min(50, remaining),
                    next_cursor=cursor,
                )
            except Exception:
                logger.error(
                    f"[MetadataService] Error fetching page {page} for '{collection_id}':\n"
                    + traceback.format_exc()
                )
                raise

            all_nfts.extend(nfts)
            logger.info(
                f"Page {page}: +{len(nfts)} NFTs (total so far: {len(all_nfts)})"
            )

            if not cursor or not nfts:
                logger.info("No more pages available.")
                break

            page += 1

        collection.nfts = all_nfts
        filename = output_filename or f"{collection_id}_metadata"

        try:
            filepath = self._storage.save(collection, filename)
        except Exception:
            logger.error(
                f"[MetadataService] Failed to save collection '{collection_id}' to storage:\n"
                + traceback.format_exc()
            )
            raise

        logger.info(
            f"Done — {len(all_nfts)} NFTs saved → {filepath}"
        )
        return collection
