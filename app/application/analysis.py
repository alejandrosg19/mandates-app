# type: ignore[attr-defined]
# pylint: disable=C0103, W0622, E1136
"""Contains all operations to manipulate analysis made to the mandates releases"""

import typing

from app.domain.analysis import Analysis, AnalysisExtended
from app.storage.analysis import AbstractAnalysisRepository
from app.storage.release import AbstractReleaseRepository
from app.storage import repository


class Service:
    """Creates a new AnalysisDomainService service to manipulate analysis domains"""

    def __init__(
        self,
        repository: AbstractAnalysisRepository,
        repository_releases: AbstractReleaseRepository,
    ):
        self.repository = repository
        self.repository_releases = repository_releases

    def get_all_analysis(self, releases_id: int) -> list[AnalysisExtended]:
        """Gets all existent mandates analysis"""
        analysis_by_releases = self.repository.find_all_by_releases_id(releases_id)
        if not analysis_by_releases:
            return []

        try:
            releases = self.repository_releases.find_by_id(releases_id)
        except repository.NotFoundError:
            return []

        analysis_extended = [
            AnalysisExtended(analysis, releases.name).to_dict()
            for analysis in analysis_by_releases
        ]
        return analysis_extended

    def get_last_analysis(self, releases_id: int) -> AnalysisExtended:
        """Gets last mandates analysis"""
        all_analysis = self.repository.find_all_by_releases_id(releases_id)
        release = self.repository_releases.find_by_id(releases_id)
        return AnalysisExtended(all_analysis[0], release.name).to_dict()

    def get_analysis_by_id_and_releases_id(
        self, id: str, releases_id: int
    ) -> dict[str, typing.Any]:
        """Gets a mandate analisis analysis"""
        analysis = self.repository.find_by_id_and_releases_id(id, releases_id)
        releases = self.repository_releases.find_by_id(releases_id)
        return AnalysisExtended(analysis, releases.name).to_dict()

    def create_analysis(
        self,
        id: str,
        releases_id: int,
        results: list[dict[str, str]],
    ) -> None:
        """Creates a new mandate analisis analysis"""
        analysis = Analysis(
            id=id,
            releases_id=releases_id,
            status="started",
            results=results,
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )
        self.repository.add(analysis)

    def delete_analysis(self, id: str, releases_id: int) -> None:
        """Removes an insight domain"""
        self.repository.remove(id, releases_id)

    def update_analysis(
        self,
        id: str,
        releases_id: int,
        status: str,
        results: list[dict[str, str]],
    ) -> None:
        """Updates a mandate analisis analysis"""
        analysis = Analysis(
            id=id,
            releases_id=releases_id,
            status=status,
            results=results,
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )
        self.repository.update(id, releases_id, analysis)
