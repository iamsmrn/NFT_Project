import time
import traceback
import requests
from typing import List, Optional, Tuple

from config import Config
from interfaces.fetcher_interface import INFTFetcher
from models.nft import NFTMetadata, NFTTrait
from models.collection import CollectionMetadata
from utils.logger import get_logger

logger = get_logger(__name__)


class OpenSeaFetcher(INFTFetcher):
    """
    Fetches NFT metadata using ONLY the free OpenSea v2 endpoints:

      ✅ GET /api/v2/chain/{chain}/contract/{address}
             → collection / contract info  (FREE)

      ✅ GET /api/v2/chain/{chain}/contract/{address}/nfts
             → paginated NFT list          (FREE)

      ✅ GET /api/v2/chain/{chain}/contract/{address}/nfts/{token_id}
             → single NFT detail           (FREE)

    collection_id must be the CONTRACT ADDRESS (0x…).
    Example: "0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D"  ← BAYC

    How to find a contract address:
      1. Open the collection on OpenSea.
      2. Click any NFT → "Details" tab → "Contract Address".
      OR search on Etherscan: https://etherscan.io
    """

    def __init__(
        self,
        api_key: str = Config.OPENSEA_API_KEY,
        chain: str = Config.DEFAULT_CHAIN,
    ):
        self._api_key = api_key
        self._base_url = Config.OPENSEA_BASE_URL
        self._chain = chain
        self._headers = {
            "accept": "application/json",
            "x-api-key": self._api_key,
        }

    # ------------------------------------------------------------------ #
    #  Internal HTTP helper — NO tenacity, clear error messages           #
    # ------------------------------------------------------------------ #

    def _get(self, endpoint: str, params: dict = None) -> dict:
        url = f"{self._base_url}/{endpoint}"
        logger.debug(f"[OpenSea] GET {url} params={params}")

        for attempt in range(1, Config.MAX_RETRIES + 1):
            try:
                response = requests.get(
                    url,
                    headers=self._headers,
                    params=params,
                    timeout=Config.TIMEOUT_SECONDS,
                )

                # ── Auth / permission errors → fail immediately, no retry ──
                if response.status_code == 401:
                    raise PermissionError(
                        "\n❌  401 Unauthorized.\n"
                        "    Your OPENSEA_API_KEY is missing or invalid.\n"
                        "    → Get a free key at: https://docs.opensea.io/reference/api-overview\n"
                        "    → Add it to your .env file: OPENSEA_API_KEY=your_key_here"
                    )
                if response.status_code == 403:
                    raise PermissionError(
                        "\n❌  403 Forbidden.\n"
                        "    Your API key does not have access to this endpoint.\n"
                        "    This fetcher uses FREE-TIER endpoints only — double-check\n"
                        "    that you are passing a valid contract address (0x…), not a slug."
                    )

                # ── Rate limit → wait and retry ──
                if response.status_code == 429:
                    wait = 2 ** attempt
                    logger.warning(f"[OpenSea] 429 Rate limited. Retrying in {wait}s… (attempt {attempt}/{Config.MAX_RETRIES})")
                    time.sleep(wait)
                    continue

                response.raise_for_status()
                return response.json()

            except PermissionError:
                raise
            except requests.exceptions.RequestException as exc:
                if attempt == Config.MAX_RETRIES:
                    logger.error(
                        f"[OpenSea] Permanent request failure after {Config.MAX_RETRIES} attempts:\n"
                        + traceback.format_exc()
                    )
                    raise
                logger.warning(
                    f"[OpenSea] Request error (attempt {attempt}/{Config.MAX_RETRIES}): {exc}\n"
                    + traceback.format_exc()
                )
                time.sleep(2 ** attempt)

        raise RuntimeError(f"[OpenSea] Failed after {Config.MAX_RETRIES} attempts: {url}")

    # ------------------------------------------------------------------ #
    #  Public interface                                                    #
    # ------------------------------------------------------------------ #

    def fetch_collection_info(self, collection_id: str) -> CollectionMetadata:
        """
        Fetch contract/collection metadata.
        collection_id = contract address (e.g. 0xBC4CA0…)
        """
        self._validate_contract_address(collection_id)
        logger.info(f"[OpenSea] Fetching contract info — chain: {self._chain}, address: {collection_id}")

        try:
            data = self._get(f"chain/{self._chain}/contract/{collection_id}")
        except Exception:
            logger.error(
                f"[OpenSea] Failed to fetch collection info for '{collection_id}':\n"
                + traceback.format_exc()
            )
            raise

        return CollectionMetadata(
            collection_id=collection_id,
            name=data.get("name") or data.get("collection"),
            description=data.get("description"),
            contract_address=collection_id,
            total_supply=data.get("total_supply"),
        )

    def fetch_nfts_by_collection(
        self,
        collection_id: str,
        limit: int = Config.DEFAULT_PAGE_SIZE,
        next_cursor: Optional[str] = None,
    ) -> Tuple[List[NFTMetadata], Optional[str]]:
        """
        Fetch a paginated page of NFTs by contract address (FREE endpoint).
        collection_id = contract address (e.g. 0xBC4CA0…)
        """
        self._validate_contract_address(collection_id)
        logger.info(
            f"[OpenSea] Fetching NFTs — chain: {self._chain}, "
            f"contract: {collection_id}, cursor: {next_cursor}"
        )

        params = {"limit": min(limit, 200)}
        if next_cursor:
            params["next"] = next_cursor

        try:
            data = self._get(f"chain/{self._chain}/contract/{collection_id}/nfts", params)
        except Exception:
            logger.error(
                f"[OpenSea] Failed to fetch NFTs for contract '{collection_id}':\n"
                + traceback.format_exc()
            )
            raise

        nfts = []
        for item in data.get("nfts", []):
            try:
                nfts.append(self._parse_nft(item))
            except Exception:
                logger.warning(
                    f"[OpenSea] Skipping NFT due to parse error (token_id={item.get('identifier', '?')}):\n"
                    + traceback.format_exc()
                )

        # Polite delay — free tier allows ~4 req/s
        time.sleep(0.3)

        return nfts, data.get("next")

    def fetch_single_nft(self, contract_address: str, token_id: str) -> NFTMetadata:
        """
        Fetch metadata for a single NFT by token ID (FREE endpoint).
        """
        self._validate_contract_address(contract_address)
        logger.info(f"[OpenSea] Fetching single NFT — contract: {contract_address}, token: {token_id}")
        try:
            data = self._get(f"chain/{self._chain}/contract/{contract_address}/nfts/{token_id}")
            return self._parse_nft(data.get("nft", data))
        except Exception:
            logger.error(
                f"[OpenSea] Failed to fetch single NFT (contract={contract_address}, token={token_id}):\n"
                + traceback.format_exc()
            )
            raise

    # ------------------------------------------------------------------ #
    #  Private helpers                                                     #
    # ------------------------------------------------------------------ #

    def _validate_contract_address(self, value: str) -> None:
        """Warn clearly if the user passed a slug instead of a contract address."""
        if not value.startswith("0x"):
            raise ValueError(
                f"\n❌  Invalid collection_id: '{value}'\n"
                "    This fetcher requires a CONTRACT ADDRESS (starts with 0x…).\n"
                "    Example: '0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D'\n\n"
                "    How to find it:\n"
                "      • Open any NFT in the collection on OpenSea\n"
                "      • Click 'Details' → copy 'Contract Address'\n"
                "      • Or search the collection on https://etherscan.io"
            )

    def _parse_nft(self, raw: dict) -> NFTMetadata:
        traits = [
            NFTTrait(
                trait_type=t.get("trait_type", ""),
                value=t.get("value"),
                display_type=t.get("display_type"),
            )
            for t in raw.get("traits", [])
        ]
        return NFTMetadata(
            token_id=str(raw.get("identifier", raw.get("token_id", ""))),
            name=raw.get("name"),
            description=raw.get("description"),
            image_url=raw.get("image_url"),
            animation_url=raw.get("animation_url"),
            external_url=raw.get("metadata_url"),
            traits=traits,
            raw_metadata=raw,
        )
