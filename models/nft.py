from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List


@dataclass
class NFTTrait:
    trait_type: str
    value: Any
    display_type: Optional[str] = None


@dataclass
class NFTMetadata:
    token_id: str
    name: Optional[str]
    description: Optional[str]
    image_url: Optional[str]
    animation_url: Optional[str]
    external_url: Optional[str]
    traits: List[NFTTrait] = field(default_factory=list)
    raw_metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "token_id": self.token_id,
            "name": self.name,
            "description": self.description,
            "image_url": self.image_url,
            "animation_url": self.animation_url,
            "external_url": self.external_url,
            "traits": [
                {
                    "trait_type": t.trait_type,
                    "value": t.value,
                    "display_type": t.display_type,
                }
                for t in self.traits
            ],
        }
