# type: ignore[misc]
# pylint: disable=C0103, W0622
"""This module defines the abstract class for the question repository"""

from abc import ABC, abstractmethod

from app.domain.question import Question


class AbstractQuestionRepository(ABC):
    """Defines all operations that can be performed for questions"""

    @abstractmethod
    def find_all(self, brand: str=None) -> list[Question]:
        """Finds all questions in the repository"""

    @abstractmethod
    def add(self, question: Question) -> int:
        """Adds a questions into the repository"""

    @abstractmethod
    def remove(self, id: int) -> None:
        """Removes a question into the repository"""

    @abstractmethod
    def update(self, id: int, question: Question) -> None:
        """Updates a question into the repository"""
