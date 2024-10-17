# type: ignore[no-untyped-def]
# pylint: disable=R0801
"""Test the ReleaseService class"""

import unittest
from unittest.mock import Mock

import app.application.release as app_releases
import app.domain.release as domain


class TestReleaseService(unittest.TestCase):
    """Test the ReleaseService class"""

    def setUp(self):
        self.repository_mock = Mock()
        self.service_mock = app_releases.Service(self.repository_mock)

    def test_get_all_releases(self):
        """Test the call to the repository to get all releases"""
        # Arrange
        data = [
            {
                "id": 1,
                "name": "releases_1",
                "brand": "mastercard",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
            {
                "id": 2,
                "name": "releases_1",
                "brand": "mastercard",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
            {
                "id": 3,
                "name": "releases_1",
                "brand": "visa",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
        ]
        expected_releases = [
            domain.Release.from_dict(data[0]),
            domain.Release.from_dict(data[1]),
            domain.Release.from_dict(data[2]),
        ]

        self.repository_mock.find_all.return_value = expected_releases

        # Act
        releases = self.service_mock.get_all_releases()

        # Assert
        self.assertEqual(releases, expected_releases)

    def test_create_releases(self):
        """Test the call to the repository to add a releases"""
        # Arrange
        expected_releases_to_add = domain.Release(
            id=0,
            name="releases_3",
            brand="visa",
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        # Act
        self.service_mock.create_releases("releases_3", "visa")

        # Assert
        self.repository_mock.add.assert_called_once_with(expected_releases_to_add)

    def test_delete_releases(self):
        """Test the call to the repository to delete a releases"""
        # Act
        self.service_mock.delete_releases(1)

        # Assert
        self.repository_mock.remove.assert_called_once_with(1)

    def test_update_releases(self):
        """Test the call to the repository to update a releases"""
        # Arrange
        expected_releases_to_update = domain.Release(
            id=4,
            name="releases_3",
            brand="visa",
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        # Act
        self.service_mock.update_releases(4, "releases_3", "visa")

        # Assert
        self.repository_mock.update.assert_called_once_with(
            4, expected_releases_to_update
        )
