# NFT Metadata Fetcher (OpenSea)

Fetch NFT metadata from any collection using the **OpenSea v2 API (free tier)**.
Built with **SOLID principles** and a **modular class architecture**.

## Setup

### 1. Unzip and enter the project
```
cd nft_metadata_fetcher
```

### 2. Create virtual environment
```
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies
```
pip install -r requirements.txt
```

### 4. Add your API key — open config.py and replace the placeholder:
```python
OPENSEA_API_KEY: str = "your_opensea_api_key_here"   # ← paste here
```
Get a free key at: https://docs.opensea.io/reference/api-overview

### 5. Set your contract address in main.py:
```python
CONTRACT_ADDRESS = "0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D"  # ← change this
```

### 6. Run
```
python main.py
```
Output saved in the `output/` folder.

---

## Popular Contract Addresses
| Collection    | Contract Address                             |
|---------------|----------------------------------------------|
| BAYC          | 0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D   |
| CryptoPunks   | 0xb47e3cd837dDF8e4c57F05d70Ab865de6e193BBB   |
| Azuki         | 0xED5AF388653567Af2F388E6224dC7C4b3241C544   |
| Doodles       | 0x8a90CAb2b38dba80c64b7734e58Ee1dB38B8992e   |

## Project Structure
```
nft_metadata_fetcher/
├── main.py              # Entry point — set CONTRACT_ADDRESS here
├── config.py            # ← Set your API key here
├── requirements.txt
├── models/              # NFTMetadata, CollectionMetadata
├── interfaces/          # Abstract base classes
├── fetchers/            # OpenSeaFetcher
├── storage/             # JSON and CSV output
├── services/            # Orchestration logic
├── utils/               # Logger, RateLimiter
└── output/              # Results saved here
```
