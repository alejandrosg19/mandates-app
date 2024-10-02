# type: ignore[no-untyped-def]
"""Test cases for the AnalysisService class."""

import unittest
from datetime import datetime
from unittest.mock import Mock
from app.application.analysis import AnalysisService
from app.domain.analysis import Analysis


class TestAnalysisService(unittest.TestCase):
    """Test cases for the AnalysisService class"""

    def setUp(self):
        self.mock_repository = Mock()
        self.service = AnalysisService(self.mock_repository)

    def test_get_all_analysis(self):
        """Test the call to the repository to get all analysis"""
        # Arrange
        data = [
            {
                "analysis_id": "id_1",
                "releases_id": 1,
                "status": "active",
                "results": [{"key": "value", "key2": "value2"}],
                "created_at": "2023-10-01T10:00:00",
                "updated_at": "2023-10-01T12:00:00",
                "deleted_at": None,
            },
            {
                "analysis_id": "id_2",
                "releases_id": 1,
                "status": "active",
                "results": [{"key": "value"}],
                "created_at": "2023-10-01T10:00:00",
                "updated_at": "2023-10-01T12:00:00",
                "deleted_at": None,
            },
            {
                "analysis_id": "id_1",
                "releases_id": 1,
                "status": "active",
                "results": [{"key": "value"}],
                "created_at": "2023-10-01T10:00:00",
                "updated_at": "2023-10-01T12:00:00",
                "deleted_at": None,
            },
        ]
        mock_analysis = [
            Analysis.from_dict(data[0]),
            Analysis.from_dict(data[1]),
            Analysis.from_dict(data[2]),
        ]
        self.mock_repository.find_all_by_release_id.return_value = mock_analysis

        # Act
        analysis = self.service.get_all_analysis(1)
        self.mock_repository.find_all_by_release_id.assert_called_once_with(1)

        # Assert
        self.assertEqual(analysis, mock_analysis)

    def test_get_analysis_by_id_and_release_id(self):
        """Test the call to the repository to get a analysis by id and release id"""
        # Arrange
        mock_analysis = Analysis(
            analysis_id="id_1",
            releases_id=1,
            status="active",
            results=[],
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 9),
            deleted_at=datetime(2024, 2, 1),
        )
        self.mock_repository.find_by_id_and_release_id.return_value = mock_analysis

        # Act
        analysis = self.service.get_analysis_by_id_and_release_id("id_1", 1)

        # Assert
        self.assertEqual(analysis, mock_analysis)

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
