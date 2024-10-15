# type: ignore[no-untyped-def]
"""Test cases for the AnalysisService class."""

import unittest
from datetime import datetime
from unittest.mock import Mock

from app.application.analysis import AnalysisService
from app.domain.analysis import Analysis, AnalysisExtended
from app.domain.release import Release


class TestAnalysisService(unittest.TestCase):
    """Test cases for the AnalysisService class"""

    def setUp(self):
        self.mock_repository = Mock()
        self.mock_repository_release = Mock()
        self.service = AnalysisService(
            self.mock_repository, self.mock_repository_release
        )

    def test_get_all_analysis(self):
        """Test the call to the repository to get all analysis"""
        # Arrange

        mock_analysis = [
            Analysis(
                analysis_id="id_1",
                releases_id=1,
                status="active",
                results='[{"key": "value", "key2": "value2"}]',
                created_at=datetime(2023, 10, 1, 10, 0),
                updated_at=datetime(2023, 10, 1, 12, 0),
                deleted_at=None,
            ),
            Analysis(
                analysis_id="id_2",
                releases_id=1,
                status="active",
                results='[{"key": "value", "key2": "value2"}]',
                created_at=datetime(2023, 10, 1, 10, 0),
                updated_at=datetime(2023, 10, 1, 12, 0),
                deleted_at=None,
            ),
            Analysis(
                analysis_id="id_3",
                releases_id=1,
                status="active",
                results='[{"key": "value", "key2": "value2"}]',
                created_at=datetime(2023, 10, 1, 10, 0),
                updated_at=datetime(2023, 10, 1, 12, 0),
                deleted_at=None,
            ),
        ]
        mock_releases = Release(
            releases_id=1,
            name="release_1",
            brand="mastercard",
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
            deleted_at=None,
        )

        expected_analysis = [
            AnalysisExtended(
                Analysis(
                    analysis_id="id_1",
                    releases_id=1,
                    status="active",
                    results='[{"key": "value", "key2": "value2"}]',
                    created_at=datetime(2023, 10, 1, 10, 0),
                    updated_at=datetime(2023, 10, 1, 12, 0),
                    deleted_at=None,
                ),
                releases_date=datetime(2024, 1, 1),
                brand="mastercard",
            ),
            AnalysisExtended(
                Analysis(
                    analysis_id="id_2",
                    releases_id=1,
                    status="active",
                    results='[{"key": "value", "key2": "value2"}]',
                    created_at=datetime(2023, 10, 1, 10, 0),
                    updated_at=datetime(2023, 10, 1, 12, 0),
                    deleted_at=None,
                ),
                releases_date=datetime(2024, 1, 1),
                brand="mastercard",
            ),
            AnalysisExtended(
                Analysis(
                    analysis_id="id_3",
                    releases_id=1,
                    status="active",
                    results='[{"key": "value", "key2": "value2"}]',
                    created_at=datetime(2023, 10, 1, 10, 0),
                    updated_at=datetime(2023, 10, 1, 12, 0),
                    deleted_at=None,
                ),
                releases_date=datetime(2024, 1, 1),
                brand="mastercard",
            ),
        ]
        self.mock_repository.find_all_by_releases_id.return_value = mock_analysis
        self.mock_repository_release.find_by_id.return_value = mock_releases

        # Act
        analysis = self.service.get_all_analysis(1)
        self.mock_repository.find_all_by_releases_id.assert_called_once_with(1)

        # Assert
        self.assertEqual(analysis[0].get("brand"), expected_analysis[0].brand)
        self.assertEqual(
            analysis[0].get("releases_date"), expected_analysis[0].releases_date
        )

    def test_get_analysis_by_id_and_releases_id(self):
        """Test the call to the repository to get a analysis by id and release id"""
        # Arrange
        mock_analysis = Analysis(
            analysis_id="id_1",
            releases_id=1,
            status="active",
            results='[{"key": "value", "key2": "value2"}]',
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 9),
            deleted_at=datetime(2024, 2, 1),
        )
        mock_release = Release(
            releases_id=1,
            name="release_1",
            brand="mastercard",
            created_at=datetime(2024, 1, 2),
            updated_at=datetime(2024, 1, 9),
            deleted_at=datetime(2024, 2, 1),
        )

        mock_analysis_extended_expected = AnalysisExtended(
            mock_analysis,
            datetime(2024, 1, 2),
            "mastercard",
        )

        self.mock_repository.find_by_id_and_releases_id.return_value = mock_analysis
        self.mock_repository_release.find_by_id.return_value = mock_release

        # Act
        analysis = self.service.get_analysis_by_id_and_releases_id("id_1", 1)

        # Assert
        self.assertEqual(analysis.get("brand"), mock_analysis_extended_expected.brand)
        self.assertEqual(
            analysis.get("releases_date"), mock_analysis_extended_expected.releases_date
        )

    def test_create_analysis(self):
        """Test the call to the repository to add a analysis"""
        # Arrange
        expected_analysis = Analysis(
            analysis_id="id_1",
            releases_id=1,
            status="started",
            results=[],
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        # Act
        self.service.create_analysis("id_1", 1, [])

        self.mock_repository.add.assert_called_once_with(expected_analysis)

    def test_delete_analysis(self):
        """Test the call to the repository to delete a analysis"""
        # Act
        self.service.delete_analysis("id_1", 1)

        # Assert
        self.mock_repository.remove.assert_called_once_with("id_1", 1)

    def test_update_analysis(self):
        """Test the call to the repository to update a analysis"""
        # Arrange
        expected_analysis = Analysis(
            analysis_id="id_1",
            releases_id=1,
            status="started",
            results=[],
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        # Act
        self.service.update_analysis("id_1", 1, "started", [])

        # Assert
        self.mock_repository.update.assert_called_once_with(
            "id_1", 1, expected_analysis
        )


if __name__ == "__main__":
    unittest.main()
