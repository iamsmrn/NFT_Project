import json
import os
import traceback
from models.collection import CollectionMetadata
from interfaces.storage_interface import IStorageHandler
from config import Config
from utils.logger import get_logger

logger = get_logger(__name__)


class JSONStorageHandler(IStorageHandler):
    """
    Persists CollectionMetadata as a formatted JSON file.
    Single Responsibility: only handles JSON serialization.
    """

    def __init__(self, output_dir: str = Config.OUTPUT_DIR):
        self._output_dir = output_dir

    def save(self, data: CollectionMetadata, filename: str) -> str:
        try:
            os.makedirs(self._output_dir, exist_ok=True)
            filepath = os.path.join(self._output_dir, f"{filename}.json")
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data.to_dict(), f, indent=2, ensure_ascii=False)
            logger.info(f"[JSONStorage] Saved → {filepath}")
            return filepath
        except Exception:
            logger.error(
                f"[JSONStorage] Failed to save '{filename}.json':\n"
                + traceback.format_exc()
            )
            raise
