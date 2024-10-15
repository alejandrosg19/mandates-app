# pylint: disable=R0902
# type: ignore[arg-type]
"""Analysis domain module."""

import json
import typing
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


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
        return Analysis(
            _analysis_id,
            _releases_id,
            _status,
            _results,
            _created_at,
            _updated_at,
            _deleted_at,
        )


class AnalysisExtended:
    """This class represents a AnalysisExtended object"""
    def __init__(self, analysis: Analysis, releases_date: datetime, brand: str):
        self.analysis_id = analysis.analysis_id
        self.releases_id = analysis.releases_id
        self.status = analysis.status
        self.results = json.loads(analysis.results)
        self.created_at = analysis.created_at
        self.updated_at = analysis.updated_at
        self.deleted_at = analysis.deleted_at
        self.releases_date = releases_date
        self.brand = brand

    def to_dict(self) -> typing.Dict[str, typing.Any]:
        """Converts a AnalysisExtended object to a dictionary"""
        return {
            "analysis_id": self.analysis_id,
            "releases_id": self.releases_id,
            "status": self.status,
            "results": self.results,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "deleted_at": self.deleted_at,
            "releases_date": self.releases_date,
            "brand": self.brand
        }
