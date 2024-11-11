# type: ignore[no-untyped-def]
"""Test the repository for the InsightDomain entity"""

import unittest
from datetime import datetime
from unittest.mock import Mock
from mysql import connector

from app.domain.insight_domain import InsightDomain
from app.storage import repository
from app.storage.mysql.insight_domain import InsightDomainRepository


class TestInsightDomainRepository(unittest.TestCase):
    """Test the InsightDomainRepository class"""

    def setUp(self):
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository_mock = InsightDomainRepository(self.connection_mock)

    def test_find_all_success(self):
        """Test the call to the repository to get all insight domains"""
        # Arrange
        insight_domain_expected = [
            InsightDomain(
                1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
            )
        ]

        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [
            (1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None)
        ]

        # Act
        insight_domain_resulted = self.repository_mock.find_all()

        # Assert
        self.assertEqual(insight_domain_expected, insight_domain_resulted)

    def test_find_all_connection_error(self):
        """Test the call to the repository to get all insight domains and
        raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        # Assert
        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_all_error(self):
        """Test the call to the repository to get all insight domains and
        raise an error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all()

        # Assert
        self.assertEqual(str(context.exception), "could not fetch insight domains")

    def test_find_all_by_releases_id_success(self):
        """Test the call to the repository to get all insight domains by releases id"""
        # Arrange
        insight_domain_expected = [
            InsightDomain(
                1, 1, "name", "mastercard", datetime(2024, 1, 1), datetime(2024, 1, 9), None
            )
        ]
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchall.return_value = [
            (1, 1, "name", "mastercard", datetime(2024, 1, 1), datetime(2024, 1, 9), None)
        ]

        # Act
        insight_domain_resulted = self.repository_mock.find_all_by_releases_id(1)

        # Assert
        self.assertEqual(insight_domain_expected, insight_domain_resulted)

    def test_find_all_by_releases_id_connection_error(self):
        """Test the call to the repository to get all insight domains by releases id and
        raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all_by_releases_id(1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_find_all_by_releases_id_error(self):
        """Test the call to the repository to get all insight domains by releases id and
        raise an error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.find_all_by_releases_id(1)

        self.assertEqual(str(context.exception), "could not fetch insight domains")

    def test_add_success(self):
        """Test the call to the repository to add a insight domain"""
        # Arrange
        insight_domain = InsightDomain(
            1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
        )
        self.connection_mock.is_connected.return_value = True

        # Act
        self.repository_mock.add(insight_domain)

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_add_connection_error(self):
        """Test the call to the repository to add a insight domain
        and raise an error when the connection is not established"""
        # Arrange
        insight_domain_expected = InsightDomain(
            1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
        )
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(insight_domain_expected)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_add_error(self):
        """Test the call to the repository to add a insight domain
        and raise an error occurs"""
        # Arrange
        insight_domain_expected = InsightDomain(
            1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
        )
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.add(insight_domain_expected)

        self.assertEqual(
            str(context.exception), "could not create a new insight domains"
        )

    def test_remove_success(self):
        """Test the call to the repository to remove a insight domain"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1

        # Act
        self.repository_mock.remove(1, 1)

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_remove_connection_error(self):
        """Test the call to the repository to remove a insight domain
        and raise an error when the connection is not established"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1, 1)

        self.assertEqual(str(context.exception), "Database connection error")

    def test_remove_not_found_error(self):
        """Test the call to the repository to remove a insight domain
        and raise an error when the insight domain is not found"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        # Act and Assert
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.remove(1, 1)

        self.assertEqual(
            str(context.exception), "no insight domain with id=1 was found"
        )

    def test_remove_error(self):
        """Test the call to the repository to remove a insight domain
        and raise an error occurs"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.remove(1, 1)

        self.assertEqual(str(context.exception), "could not remove insight domain")

    def test_update_success(self):
        """Test the call to the repository to update a insight domain"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1

        # Act
        self.repository_mock.update(
            1,
            1,
            InsightDomain(
                1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
            ),
        )

        # Assert
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_update_connection_error(self):
        """Test the call to the repository to update a insight domain"""
        # Arrange
        self.connection_mock.is_connected.return_value = False

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(
                1,
                1,
                InsightDomain(
                    1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
                ),
            )

        self.assertEqual(str(context.exception), "Database connection error")

    def test_update_not_found_error(self):
        """Test the call to the repository to update a insight domain"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 0

        # Act and Assert
        with self.assertRaises(repository.NotFoundError) as context:
            self.repository_mock.update(
                1,
                1,
                InsightDomain(
                    1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
                ),
            )

        self.assertEqual(
            str(context.exception), "no insight domain with id=1 was found"
        )

    def test_update_error(self):
        """Test the call to the repository to update a insight domain"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.execute.side_effect = connector.Error("Simulated MySQL error")

        # Act and Assert
        with self.assertRaises(repository.RepositoryError) as context:
            self.repository_mock.update(
                1,
                1,
                InsightDomain(
                    1, 1, "name", "visa", datetime(2024, 1, 1), datetime(2024, 1, 9), None
                ),
            )

        self.assertEqual(str(context.exception), "could not update insight domain")


if __name__ == "__main__":
    unittest.main()
