"""Analysis domain module."""

from typing import Optional
import typing
from datetime import datetime
from dataclasses import dataclass


@dataclass
class Analysis:
    """This class represents a Analysis object"""

    analysis_id: str
    releases_id: int
    status: str
    results: typing.List[dict]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    deleted_at: Optional[datetime]

    @staticmethod
    def from_dict(obj: dict) -> "Analysis":
        """Converts a dictionary to a Analysis object"""
        results = obj.get("results")
        if results is not None and all(isinstance(item, dict) for item in results):
            _results = results
        else:
            _results = []

        releases = obj.get("releases_id")

        _analysis_id = str(obj.get("analysis_id"))
        _releases_id = releases if releases is not None else 0
        _status = str(obj.get("status"))
        _created_at: Optional[datetime] = (
            datetime.fromisoformat(obj["created_at"]) if isinstance(obj.get("created_at"), str) else None)
        _updated_at: Optional[datetime] = (
            datetime.fromisoformat(obj["updated_at"]) if isinstance(obj.get("updated_at"), str) else None)
        _deleted_at: Optional[datetime] = (
            datetime.fromisoformat(obj["deleted_at"]) if isinstance(obj.get("deleted_at"), str) else None)
        return Analysis(
            _analysis_id,
            _releases_id,
            _status,
            _results,
            _created_at,
            _updated_at,
            _deleted_at,
        )
