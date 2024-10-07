"""This module defines the abstract class for the analysis repository"""

import typing
from abc import ABC, abstractmethod
from app.domain.analysis import Analysis


class AbstractAnalysisRepository(ABC):
    """Defines all operations that can be performed for mandate analisis analysis"""

    @abstractmethod
    def find_all_by_release_id(self, release_id: int) -> typing.List[Analysis]:
        """Finds all analysis in the repository"""

    @abstractmethod
    def find_by_id_and_release_id(
        self, analysis_id: str, release_id: int
    ) -> typing.List[Analysis]:
        """Finds all analysis in the repository"""

    @abstractmethod
    def add(self, analysis: Analysis) -> None:
        """Adds a analysis into the repository"""

    @abstractmethod
    def remove(self, analysis_id: str, release_id: int) -> None:
        """Removes a analysis into the repository"""

    @abstractmethod
    def update(
        self, analysis_id: str, release_id: int, analysis: Analysis
    ) -> None:
        """Adds a analysis into the repository"""
