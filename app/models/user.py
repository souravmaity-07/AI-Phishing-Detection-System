"""User data model (reference structure)."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    id: int
    name: str
    email: str
    role: str  # 'user' | 'admin'
    created_at: datetime | None = None
