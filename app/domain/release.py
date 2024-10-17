# pylint: disable=C0103, W0622
# type: ignore[arg-type]
"""This module contains the Release class"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Release:
    """This class represents a Release object"""

    id: int
    name: str
    brand: str
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    deleted_at: Optional[datetime]

    @staticmethod
    def from_dict(obj: dict) -> "Release":
        """Converts a dictionary to a Release object"""
        _id = int(obj.get("id"))
        _name = str(obj.get("name"))
        _brand = str(obj.get("brand"))
        _created_at = datetime.fromisoformat(obj.get("created_at"))
        _updated_at = datetime.fromisoformat(obj.get("updated_at"))
        _deleted_at = datetime.fromisoformat(obj.get("deleted_at"))
        return Release(
            _id, _name, _brand, _created_at, _updated_at, _deleted_at
        )
