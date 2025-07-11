"""Domain entity representing a mandate document"""

from datetime import datetime
from typing import Optional
from dataclasses import dataclass

@dataclass
class Mandate:
    """Represents a mandate document"""
    id: str
    brand: str
    file_name: str
    file_url: str
    file_content: str
    release_id: Optional[str]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    last_analyzed_at: Optional[datetime]

    @staticmethod
    def from_dict(obj: dict) -> 'Mandate':
        """Converts a dictionary to a Mandate object"""
        _id = str(obj.get("id"))
        _brand = str(obj.get("brand"))
        _file_name = str(obj.get("file_name"))
        _file_url = str(obj.get("file_url"))
        _file_content = str(obj.get("file_content"))
        _release_id = str(obj.get("release_id")) if obj.get("release_id") else None
        _created_at = datetime.fromisoformat(obj["created_at"]) if obj.get("created_at") else None
        _updated_at = datetime.fromisoformat(obj["updated_at"]) if obj.get("updated_at") else None
        _last_analyzed_at = datetime.fromisoformat(obj["last_analyzed_at"]) if obj.get("last_analyzed_at") else None
        return Mandate(
            id=_id,
            brand=_brand,
            file_name=_file_name,
            file_url=_file_url,
            file_content=_file_content,
            release_id=_release_id,
            created_at=_created_at,
            updated_at=_updated_at,
            last_analyzed_at=_last_analyzed_at
        )