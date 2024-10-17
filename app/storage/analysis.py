# type: ignore[attr-defined]
# pylint: disable=C0103, W0622
"""This module defines the abstract class for the analysis repository"""

import typing
from abc import ABC, abstractmethod

import app.domain.analysis as domain


class AbstractAnalysisRepository(ABC):
    """Defines all operations that can be performed for mandate analisis analysis"""

    @abstractmethod
    def find_all_by_releases_id(self, releases_id: int) -> typing.List[domain.Analysis]:
        """Finds all analysis in the repository"""

    @abstractmethod
    def find_by_id_and_releases_id(
        self, id: str, releases_id: int
    ) -> domain.Analysis:
        """Finds all analysis in the repository"""

    @abstractmethod
    def add(self, analysis: domain.Analysis) -> None:
        """Adds a analysis into the repository"""

    @abstractmethod
    def remove(self, id: str, releases_id: int) -> None:
        """Removes a analysis into the repository"""

    @abstractmethod
    def update(self, id: str, releases_id: int, analysis: domain.Analysis) -> None:
        """Adds a analysis into the repository"""
