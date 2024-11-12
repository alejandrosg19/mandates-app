# type: ignore[arg-type]
"""This module contains the InsightDomain class"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class InsightDomain:
    """This class represents a InsightDomain object"""

    insight_domain_id: int
    releases_id: int
    name: str
    brand: str
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    deleted_at: Optional[datetime]

    @staticmethod
    def from_dict(obj: dict) -> "InsightDomain":
        """Converts a dictionary to a InsightDomain object"""
        _insight_domain_id = int(obj.get("insight_domain_id"))
        _releases_id = int(obj.get("releases_id"))
        _name = str(obj.get("name"))
        _brand = str(obj.get("brand"))
        _created_at: Optional[datetime] = (
            datetime.fromisoformat(obj["created_at"])
            if isinstance(obj.get("created_at"), str)
            else None
        )
        _updated_at: Optional[datetime] = (
            datetime.fromisoformat(obj["updated_at"])
            if isinstance(obj.get("updated_at"), str)
            else None
        )
        _deleted_at: Optional[datetime] = (
            datetime.fromisoformat(obj["deleted_at"])
            if isinstance(obj.get("deleted_at"), str)
            else None
        )
        return InsightDomain(
            _insight_domain_id,
            _releases_id,
            _name,
            _brand,
            _created_at,
            _updated_at,
            _deleted_at,
        )
