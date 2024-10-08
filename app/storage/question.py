"""This module defines the abstract class for the question repository"""

import typing
from abc import ABC, abstractmethod

from app.domain.question import Question


class AbstractQuestionRepository(ABC):
    """Defines all operations that can be performed for questions"""

    @abstractmethod
    def find_all(self) -> typing.List[Question]:
        """Finds all questions in the repository"""

    @abstractmethod
    def add(self, question: Question) -> None:
        """Adds a questions into the repository"""

    @abstractmethod
    def remove(self, question_id: int) -> None:
        """Removes a question into the repository"""

    @abstractmethod
    def update(self, question_id: int, question: Question) -> None:
        """Updates a question into the repository"""
