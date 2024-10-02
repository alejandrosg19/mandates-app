"""This module contains the InsightDomain class"""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class InsightDomain:
    """This class represents a InsightDomain object"""
    insight_domain_id: int
    release_id: int
    name: str
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime

    @staticmethod
    def from_dict(obj: dict) -> "InsightDomain":
        """Converts a dictionary to a InsightDomain object"""
        _insight_domain_id = int(obj.get("insight_domain_id"))
        _release_id = int(obj.get("release_id"))
        _name = str(obj.get("name"))
        _created_at = datetime.fromisoformat(obj.get("created_at"))
        _updated_at = datetime.fromisoformat(obj.get("updated_at"))
        _deleted_at = datetime.fromisoformat(obj.get("deleted_at"))
        return InsightDomain(_insight_domain_id, _release_id, _name, _created_at, _updated_at, _deleted_at)
