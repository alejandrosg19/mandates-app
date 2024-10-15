"""This module defines the abstract class for the release repository"""

import typing
from abc import ABC, abstractmethod

from app.domain.release import Release


class AbstractReleaseRepository(ABC):
    """Defines all operations that can be performed for questions"""

    @abstractmethod
    def find_all(self) -> typing.List[Release]:
        """Finds all releases in the repository"""

    @abstractmethod
    def find_by_id(self, releases_id: int) -> Release:
        """Finds a release wuth the given id in the repository"""

    @abstractmethod
    def add(self, release: Release) -> None:
        """Adds a questions into the repository"""

    @abstractmethod
    def remove(self, releases_id: int) -> None:
        """Removes a question into the repository"""

    @abstractmethod
    def update(self, releases_id: int, release: Release) -> None:
        """Updates a question into the repository"""
