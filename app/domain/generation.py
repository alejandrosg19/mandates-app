"""Generation domain module."""
import typing
from datetime import datetime
from dataclasses import dataclass


@dataclass
class Generation:
    """This class represents a Generation object"""
    generation_id: str
    releases_id: int
    status: str
    results: typing.List[dict]
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime

    @staticmethod
    def from_dict(obj: dict) -> "Generation":
        """Converts a dictionary to a Generation object"""
        _generation_id = str(obj.get("generation_id"))
        _releases_id = int(obj.get("releases_id"))
        _status = str(obj.get("status"))
        _results = str(obj.get("results"))
        _created_at = datetime.fromisoformat(obj.get("created_at")) if obj.get("created_at") else None
        _updated_at = datetime.fromisoformat(obj.get("updated_at")) if obj.get("updated_at") else None
        _deleted_at = datetime.fromisoformat(obj.get("deleted_at")) if obj.get("deleted_at") else None
        return Generation(_generation_id, _releases_id, _status, _results, _created_at, _updated_at, _deleted_at)
