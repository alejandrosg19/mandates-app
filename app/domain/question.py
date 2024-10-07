"""This module contains the Question class"""

from datetime import datetime
from dataclasses import dataclass
from typing import Optional

@dataclass
class Question:
    """This class represents a Question object"""

    question_id: int
    name: str
    question: str
    prompt: str
    yes_or_no: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    deleted_at: Optional[datetime]

    @staticmethod
    def from_dict(obj: dict) -> "Question":
        """Converts a dictionary to a Question object"""
        _question_id = int(obj.get("question_id"))
        _name = str(obj.get("name"))
        _question = str(obj.get("question"))
        _prompt = str(obj.get("prompt"))
        _yes_or_no = bool(obj.get("yes_or_no"))
        print(f"obj.get('created_at'): {obj.get('created_at')}, type: {type(obj.get('created_at'))}")
        _created_at: Optional[datetime] = (
            datetime.fromisoformat(obj["created_at"]) if isinstance(obj.get("created_at"), str) else None)
        _updated_at: Optional[datetime] = (
            datetime.fromisoformat(obj["updated_at"]) if isinstance(obj.get("updated_at"), str) else None)
        _deleted_at: Optional[datetime] = (
            datetime.fromisoformat(obj["deleted_at"]) if isinstance(obj.get("deleted_at"), str) else None)
        return Question(
            _question_id,
            _name,
            _question,
            _prompt,
            _yes_or_no,
            _created_at,
            _updated_at,
            _deleted_at,
        )
