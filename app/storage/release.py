# type: ignore[attr-defined]
"""This module defines the abstract class for the releases repository"""

import typing
from abc import ABC, abstractmethod

import app.domain.release as domain


class AbstractReleaseRepository(ABC):
    """Defines all operations that can be performed for questions"""

    @abstractmethod
    def find_all(self) -> typing.List[domain.Release]:
        """Finds all releases in the repository"""

    @abstractmethod
    def find_by_id(self, releases_id: int) -> domain.Release:
        """Finds a releases wuth the given id in the repository"""

    @abstractmethod
    def add(self, releases: domain.Release) -> None:
        """Adds a questions into the repository"""

    @abstractmethod
    def remove(self, releases_id: int) -> None:
        """Removes a question into the repository"""

    @abstractmethod
    def update(self, releases_id: int, releases: domain.Release) -> None:
        """Updates a question into the repository"""
