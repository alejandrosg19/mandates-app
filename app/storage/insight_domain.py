# type: ignore[attr-defined]
"""This module defines the abstract class for the insight domain repository"""

import typing
from abc import ABC, abstractmethod

import app.domain.insight_domain as domain


class AbstractInsightDomainRepository(ABC):
    """Defines all operations that can be performed for insight domains"""

    @abstractmethod
    def find_all(self) -> typing.List[domain.InsightDomain]:
        """Finds all insight domains in the repository"""

    @abstractmethod
    def find_all_by_releases_id(self, releases_id: int) -> typing.List[domain.InsightDomain]:
        """Finds all insight domains in the repository"""

    @abstractmethod
    def add(self, insight_domain: domain.InsightDomain) -> None:
        """Adds a insight domain into the repository"""

    @abstractmethod
    def remove(self, insight_domain_id: int, releases_id: int) -> None:
        """Removes a insight domain into the repository"""

    @abstractmethod
    def update(
        self, insight_domain_id: int, releases_id: int, insight_domain: domain.InsightDomain
    ) -> None:
        """Updates a insight domain into the repository"""
