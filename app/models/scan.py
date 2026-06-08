"""URL scan result model (reference structure)."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class URLScan:
    id: int
    user_id: int | None
    url: str
    label: str  # 'phishing' | 'safe'
    confidence: float
    scanned_at: datetime | None = None
