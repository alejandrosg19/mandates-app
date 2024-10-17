# type: ignore[attr-defined]
# pylint: disable=R0801

"""Test cases for the ReleaseRepository class in the app.storage.mysql.release module."""

import unittest
from datetime import datetime
from unittest.mock import Mock
from mysql import connector

from app.domain.release import Release
from app.storage import repository
from app.storage.mysql.release import ReleaseRepository


class TestReleaseRepository(unittest.TestCase):
    """Test cases for the ReleaseRepository class
    in the app.storage.mysql.release module."""

    def setUp(self):
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository_mock = ReleaseRepository(self.connection_mock)

    def test_find_all_success(self):
        """Test the call to the repository to get all releases"""
        # Arrange
        releases_expected = [
            Release(1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None)
        ]
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [
            (1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None)
        ]

        # Act
        releases_resulted = self.repository_mock.find_all()

        # Assert
        self.assertEqual(releases_expected, releases_resulted)

    def test_find_all_connection_error(self):
        # pylint: disable=R0801
        """Test the call to the repository to get all releases
        and a connection error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_all_error(self):
        """Test the call to the repository to get all releases
        and a repository error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        self.assertEqual(str(context.exception), "could not fetch releases")

    def test_find_by_id_success(self):
        """Test the call to the repository to get a releases by id"""
        # Arrange
        releases_expected = Release(
            1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
        )
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchone.return_value = (
            1,
            "name",
            "visa",
            datetime(2024, 1, 1),
            datetime(2024, 1, 9),
            None,
        )

        # Act
        releases_resulted = self.repository_mock.find_by_id(1)

        # Assert
        self.assertEqual(releases_expected, releases_resulted)

    def test_find_by_id_connection_error(self):
        """Test the call to the repository to get a releases by id
        and a connection error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_by_id(1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_by_id_not_found_error(self) -> None:
        """Test the call to the repository to get a releases by id
        and the item is not found"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchone.return_value = None

        # Act and Assert
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.find_by_id(1)

        self.assertEqual(str(context.exception), "could not find the releases with id=1")

    def test_find_by_id_error(self):
        """Test the call to the repository to get a releases by id
        and a repository error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_by_id(1)

        self.assertEqual(str(context.exception), "could not fetch releases")

    def test_add_success(self):
        """Test the call to the repository to add a releases"""
        # Arrange
        releases = Release(
            1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
        )
        self.connection_mock.is_connected.return_value = True

        # Act
        self.repository_mock.add(releases)

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_add_connection_error(self):
        """Test the call to the repository to add a releases
        and a connection error occurs"""
        # Arrange
        releases = Release(
            1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
        )
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(releases)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_add_error(self):
        """Test the call to the repository to add a releases
        and a repository error occurs"""
        # Arrange
        releases_expected = Release(
            1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
        )
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(releases_expected)

        self.assertEqual(str(context.exception), "could not create new releases")

    def test_remove_success(self):
        """Test the call to the repository to remove a releases"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1

        # Act
        self.repository_mock.remove(1)

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_remove_connection_error(self):
        """Test the call to the repository to remove a releases
        and a connection error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = False
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1)

        # Act and Assert
        self.assertEqual(str(context.exception), "Database connection error")

    def test_remove_not_found_error(self):
        """Test the call to the repository to remove a releases
        and the item to remove is not found"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        # Act and Assert
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "no releases with id=1 was found")

    def test_remove_error(self):
        """Test the call to the repository to remove a releases
        and a repository error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1)

        self.assertEqual(str(context.exception), "could not remove releases")

    def test_update_success(self):
        """Test the call to the repository to update a releases"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1

        # Act
        self.repository_mock.update(
            1,
            Release(
                1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
            ),
        )

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_update_connection_error(self):
        """Test the call to the repository to update a releases
        and a connection error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(
                1,
                Release(
                    1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
                ),
            )

        self.assertEqual(str(context.exception), "Database connection error")

    def test_update_not_found_error(self):
        """Test the call to the repository to update a releases
        and the item to update is not found"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        # Act and Assert
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.update(
                1,
                Release(
                    1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
                ),
            )

        self.assertEqual(str(context.exception), "no releases with id=1 was found")

    def test_update_error(self):
        """Test the call to the repository to update a releases
        and a repository error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(
                1,
                Release(
                    1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
                ),
            )

        self.assertEqual(str(context.exception), "could not update releases")


if __name__ == "__main__":
    unittest.main()
