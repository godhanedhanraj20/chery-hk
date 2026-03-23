from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

@dataclass
class MediaMetadata:
    raw_name: str
    title: Optional[str] = None
    season: Optional[int] = None
    episode: Optional[int] = None
    year: Optional[int] = None
    quality: Optional[str] = None
    source: Optional[str] = None
    codec: Optional[str] = None
    type: str = "unknown"
    confidence: float = 0.0
    is_batch: bool = False
    audio: List[str] = field(default_factory=list)
    subtitles: List[str] = field(default_factory=list)
    parsed_fields: Dict[str, Any] = field(default_factory=dict)
