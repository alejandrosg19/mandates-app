"""This module contains the Release class"""

from typing import Optional
from datetime import datetime
from dataclasses import dataclass


@dataclass
class Release:
    """This class represents a Release object"""

    release_id: int
    name: str
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    deleted_at: Optional[datetime]

    @staticmethod
    def from_dict(obj: dict) -> "Release":
        """Converts a dictionary to a Release object"""
        _release_id = int(obj.get("release_id"))
        _name = str(obj.get("name"))
        _created_at = datetime.fromisoformat(obj.get("created_at"))
        _updated_at = datetime.fromisoformat(obj.get("updated_at"))
        _deleted_at = datetime.fromisoformat(obj.get("deleted_at"))
        return Release(_release_id, _name, _created_at, _updated_at, _deleted_at)
