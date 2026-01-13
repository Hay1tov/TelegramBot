"""
Database models and schema definitions.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Movie:
    """Movie data model."""
    code: str
    channel_id: str
    message_id: int
    title: str
    created_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """Convert movie to dictionary."""
        return {
            "code": self.code,
            "channel_id": self.channel_id,
            "message_id": self.message_id,
            "title": self.title,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

