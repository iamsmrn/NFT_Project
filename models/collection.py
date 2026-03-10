from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from models.nft import NFTMetadata


@dataclass
class CollectionMetadata:
    collection_id: str
    name: Optional[str]
    description: Optional[str]
    contract_address: Optional[str]
    total_supply: Optional[int]
    nfts: List[NFTMetadata] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "collection_id": self.collection_id,
            "name": self.name,
            "description": self.description,
            "contract_address": self.contract_address,
            "total_supply": self.total_supply,
            "nft_count": len(self.nfts),
            "nfts": [n.to_dict() for n in self.nfts],
        }
