# pylint: disable=R0902
"""This module contains the Question class"""

from dataclasses import dataclass
from datetime import datetime
import typing


@dataclass
class Question:
    """This class represents a Question object"""

    question_id: int
    name: str
    question: str
    prompt: str
    yes_or_no: bool
    created_at: typing.Optional[datetime]
    updated_at: typing.Optional[datetime]
    deleted_at: typing.Optional[datetime]

    @staticmethod
    def from_dict(obj: dict) -> "Question":
        """Converts a dictionary to a Question object"""
        _question_id = convert_to_int(obj.get("question_id"))
        _name = str(obj.get("name"))
        _question = str(obj.get("question"))
        _prompt = str(obj.get("prompt"))
        _yes_or_no = bool(obj.get("yes_or_no"))
        _created_at: typing.Optional[datetime] = (
            datetime.fromisoformat(obj["created_at"])
            if isinstance(obj.get("created_at"), str)
            else None
        )
        _updated_at: typing.Optional[datetime] = (
            datetime.fromisoformat(obj["updated_at"])
            if isinstance(obj.get("updated_at"), str)
            else None
        )
        _deleted_at: typing.Optional[datetime] = (
            datetime.fromisoformat(obj["deleted_at"])
            if isinstance(obj.get("deleted_at"), str)
            else None
        )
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


def convert_to_int(value: typing.Optional[typing.Any]) -> int:
    """Converts a value to an integer"""
    if value is None:
        raise ValueError("Value can not be None")
    return int(value)
