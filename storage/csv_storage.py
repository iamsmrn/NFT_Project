import csv
import os
import traceback
from models.collection import CollectionMetadata
from interfaces.storage_interface import IStorageHandler
from config import Config
from utils.logger import get_logger

logger = get_logger(__name__)


class CSVStorageHandler(IStorageHandler):
    """
    Persists CollectionMetadata as a flat CSV file.
    Each row represents one NFT. Traits are serialized as a string.
    """

    def __init__(self, output_dir: str = Config.OUTPUT_DIR):
        self._output_dir = output_dir

    def save(self, data: CollectionMetadata, filename: str) -> str:
        try:
            os.makedirs(self._output_dir, exist_ok=True)
            filepath = os.path.join(self._output_dir, f"{filename}.csv")

            rows = []
            for nft in data.nfts:
                try:
                    row = nft.to_dict()
                    row["traits"] = str(row["traits"])  # flatten for CSV
                    row["collection_id"] = data.collection_id
                    row["collection_name"] = data.name
                    rows.append(row)
                except Exception:
                    logger.warning(
                        f"[CSVStorage] Skipping NFT due to serialization error "
                        f"(token_id={getattr(nft, 'token_id', '?')}):\n"
                        + traceback.format_exc()
                    )

            if rows:
                with open(filepath, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                    writer.writeheader()
                    writer.writerows(rows)
            else:
                logger.warning("[CSVStorage] No NFTs to save.")

            logger.info(f"[CSVStorage] Saved → {filepath}")
            return filepath
        except Exception:
            logger.error(
                f"[CSVStorage] Failed to save '{filename}.csv':\n"
                + traceback.format_exc()
            )
            raise
