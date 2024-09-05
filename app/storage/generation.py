"""This module defines the abstract class for the generation repository"""
import typing
from abc import ABC, abstractmethod
from app.domain.generation import Generation


class AbstractGenerationRepository(ABC):
    """Defines all operations that can be performed for mandate analisis generations"""

    @abstractmethod
    def find_all_by_release_id(self, release_id: int) -> typing.List[Generation]:
        """Finds all generations in the repository"""

    @abstractmethod
    def find_by_id_and_release_id(self, generation_id: str, release_id: int) -> typing.List[Generation]:
        """Finds all generations in the repository"""

    @abstractmethod
    def add(self, generation: Generation) -> None:
        """Adds a generation into the repository"""

    @abstractmethod
    def remove(self, generation_id: str, release_id: int) -> None:
        """Removes a generation into the repository"""

    @abstractmethod
    def update(self, generation_id: str, release_id: int, generation: Generation) -> None:
        """Adds a generation into the repository"""
