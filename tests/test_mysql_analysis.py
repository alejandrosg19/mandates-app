# pylint: disable=W0621
# type: ignore[no-untyped-def]
"""Tests for the AnalysisRepository class in the app.storage.mysql.analysis module."""

import unittest
from datetime import datetime
from unittest.mock import Mock
from mysql import connector

from app.domain.analysis import Analysis
from app.storage import repository
from app.storage.mysql.analysis import AnalysisRepository


class TestAnalysisRepository(unittest.TestCase):
    """Tests for the AnalysisRepository class"""

    def setUp(self):
        # Create a mock for the connection and cursor
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository = AnalysisRepository(self.connection_mock)

    def test_find_all_by_releases_id_success(self):
        """Test the call to the repository to get all analysis by releases id"""
        # Arrange
        analysis_expected = [
            Analysis(
                "id_1",
                1,
                "active",
                [],
                datetime(2024, 1, 1),
                datetime(2024, 1, 9),
                None,
            )
        ]
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [
            ("id_1", 1, "active", [], datetime(2024, 1, 1), datetime(2024, 1, 9), None)
        ]

        # Act
        analysis_resulted = self.repository.find_all_by_releases_id(1)

        # Assert
        self.assertEqual(analysis_expected, analysis_resulted)

    def test_find_all_by_releases_id_no_connection(self):
        """Test the call to the repository to get all analysis
        and raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False
        self.connection_mock.cursor.close.return_value = Mock()

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.find_all_by_releases_id(1)

        # Assert
        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_by_id_and_releases_id_success(self):
        """Test the call to the repository to get a analysis by id and releases id
        and check if the cursor was called"""
        # Arrange
        analysis_expected = Analysis(
            "id_1",
            1,
            "active",
            [],
            datetime(2024, 1, 1),
            datetime(2024, 1, 9),
            None,
        )

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchone.return_value = (
            "id_1",
            1,
            "active",
            [],
            datetime(2024, 1, 1),
            datetime(2024, 1, 9),
            None,
        )

        # Act
        analysis_resulted = self.repository.find_by_id_and_releases_id("id_1", 1)

        # Assert
        self.assertEqual(analysis_expected, analysis_resulted)

    def test_find_by_id_and_releases_id_no_connection(self):
        """Test the call to the repository to get a analysis by id and
        releases id and raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False
        self.connection_mock.cursor.close.return_value = Mock()

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.find_by_id_and_releases_id("id", 1)

        # Assert
        self.assertEqual(str(context.exception), "could not fetch analysis")

    def test_add_success(self):
        """Test the call to the repository to add a analysis"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock

        # Act
        self.repository.add(
            Analysis(
                "id_1",
                1,
                "active",
                [],
                datetime(2024, 1, 1),
                datetime(2024, 1, 9),
                datetime(2024, 1, 9),
            )
        )

        # Assert
        self.cursor_mock.close.assert_called_once()

    def test_add_connection_error(self):
        """Test the call to the repository to add a analysis
        and raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.add(
                Analysis(
                    "id_1",
                    1,
                    "active",
                    [],
                    datetime(2024, 1, 1),
                    datetime(2024, 1, 9),
                    datetime(2024, 1, 9),
                )
            )

        # Assert
        self.assertEqual(str(context.exception), "Database connection error")

    def test_add_mysql_error(self):
        """Test the call to the repository to add a analysis
        and raise an error when a MySQL error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 1
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")
        analysis = Analysis(
            "id_1",
            1,
            "active",
            [],
            datetime(2024, 1, 1),
            datetime(2024, 1, 9),
            datetime(2024, 1, 9),
        )

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.add(analysis)

        # Assert
        self.assertEqual(str(context.exception), "could not create a new analysis")

    def test_remove_success(self):
        """Test the call to the repository to delete a analysis"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 1

        # Act
        self.repository.remove("id_1", 1)

        # Assert
        self.cursor_mock.close.assert_called_once()

    def test_remove_connection_error(self):
        """Test the call to the repository to delete a analysis
        and raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.remove("id_1", 1)

        # Assert
        self.assertEqual(str(context.exception), "Database connection error")

    def test_remove_not_found_error(self):
        """Test the call to the repository to delete a analysis
        and raise an error when the analysis was not found"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 0

        # Act
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository.remove("id_1", 1)

        # Assert
        self.assertEqual(
            str(context.exception),
            "no analisis analysis with id=id_1 and releases_id=1 was found",
        )

    def test_remove_error(self):  # type: ignore[no-untyped-def]
        """Test the call to the repository to delete a analysis
        and raise an error when a MySQL error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 1  # Simulate one row has been updated
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.remove("id_1", 1)

        # Assert
        self.assertEqual(str(context.exception), "could not remove analysis")

    def test_update_success(self):
        """Test the call to the repository to update a analysis"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock

        # Act
        self.repository.update(
            "id_1",
            1,
            Analysis(
                "id_1",
                1,
                "active",
                [],
                datetime(2024, 1, 1),
                datetime(2024, 1, 9),
                datetime(2024, 1, 9),
            ),
        )

        # Assert
        self.cursor_mock.close.assert_called_once()

    def test_update_connection_error(self):
        """Test the call to the repository to update a analysis"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.update(
                "id_1",
                1,
                Analysis(
                    "id_1",
                    1,
                    "active",
                    [],
                    datetime(2024, 1, 1),
                    datetime(2024, 1, 9),
                    datetime(2024, 1, 9),
                ),
            )

        # Assert
        self.assertEqual(str(context.exception), "Database connection error")

    def test_update_not_found_error(self):
        """Test the call to the repository to update a analysis
        and raise an error when the analysis was not found"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 0

        # Act
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository.update(
                "id_1",
                1,
                Analysis(
                    "id_1",
                    1,
                    "active",
                    [],
                    datetime(2024, 1, 1),
                    datetime(2024, 1, 9),
                    datetime(2024, 1, 9),
                ),
            )

        # Assert
        self.assertEqual(
            str(context.exception),
            "no analisis analysis with id=id_1 and releases_id=1 was found",
        )

    def test_update_mysql_error(self):
        """Test the call to the repository to update a analysis"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.cursor_mock.rowcount = 1  # Simulate one row has been updated
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")
        analysis = Analysis(
            "id_1",
            1,
            "active",
            [],
            datetime(2024, 1, 1),
            datetime(2024, 1, 9),
            datetime(2024, 1, 9),
        )

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository.update("id_1", 1, analysis)

        # Assert
        self.assertEqual(str(context.exception), "could not update analysis")


if __name__ == "__main__":
    unittest.main()
