"""
NFT Metadata Fetcher — OpenSea (Free Tier)
===========================================
Uses only FREE OpenSea v2 endpoints — no paid plan required.

collection_id = CONTRACT ADDRESS (0x…)  ← NOT the collection slug

How to find the contract address:
  1. Open any NFT in the collection on OpenSea
  2. Click "Details" tab → copy "Contract Address"
  OR search on https://etherscan.io

Popular contract addresses:
  BAYC        → 0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D
  CryptoPunks → 0xb47e3cd837dDF8e4c57F05d70Ab865de6e193BBB
  Azuki       → 0xED5AF388653567Af2F388E6224dC7C4b3241C544
  Doodles     → 0x8a90CAb2b38dba80c64b7734e58Ee1dB38B8992e
"""

import traceback

from config import Config
from fetchers.opensea_fetcher import OpenSeaFetcher
from storage.json_storage import JSONStorageHandler
from storage.csv_storage import CSVStorageHandler
from services.metadata_service import NFTMetadataService
from utils.logger import get_logger

logger = get_logger("main")


def run_opensea_json(contract_address: str, max_nfts: int = 50) -> None:
    """Fetch NFTs from OpenSea (free tier) and save as JSON."""
    try:
        fetcher = OpenSeaFetcher(api_key=Config.OPENSEA_API_KEY, chain=Config.DEFAULT_CHAIN)
        storage = JSONStorageHandler()
        service = NFTMetadataService(fetcher=fetcher, storage=storage)

        collection = service.fetch_and_save(
            collection_id=contract_address,
            max_nfts=max_nfts,
            output_filename=f"{contract_address[:10]}_opensea_json",
        )
        print(f"\n✅ OpenSea (JSON) | '{collection.name}' — {len(collection.nfts)} NFTs fetched\n")
    except Exception:
        logger.error(
            f"[main] run_opensea_json failed for contract '{contract_address}':\n"
            + traceback.format_exc()
        )
        raise


def run_opensea_csv(contract_address: str, max_nfts: int = 50) -> None:
    """Fetch NFTs from OpenSea (free tier) and save as CSV."""
    try:
        fetcher = OpenSeaFetcher(api_key=Config.OPENSEA_API_KEY, chain=Config.DEFAULT_CHAIN)
        storage = CSVStorageHandler()
        service = NFTMetadataService(fetcher=fetcher, storage=storage)

        collection = service.fetch_and_save(
            collection_id=contract_address,
            max_nfts=max_nfts,
            output_filename=f"{contract_address[:10]}_opensea_csv",
        )
        print(f"\n✅ OpenSea (CSV) | '{collection.name}' — {len(collection.nfts)} NFTs fetched\n")
    except Exception:
        logger.error(
            f"[main] run_opensea_csv failed for contract '{contract_address}':\n"
            + traceback.format_exc()
        )
        raise


if __name__ == "__main__":
    # ── Bored Ape Yacht Club (Ethereum) ──────────────────────────────────
    CONTRACT_ADDRESS = "0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D"

    try:
        # Save output as JSON
        run_opensea_json(contract_address=CONTRACT_ADDRESS, max_nfts=50)

        # Save output as CSV instead (uncomment to use)
        # run_opensea_csv(contract_address=CONTRACT_ADDRESS, max_nfts=50)

    except Exception:
        logger.error("[main] Unhandled exception — full traceback:\n" + traceback.format_exc())
        raise SystemExit(1)

