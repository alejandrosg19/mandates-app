# type: ignore[no-untyped-def]
"""Test cases for InsightDomainService"""

import unittest
from unittest.mock import Mock

from app.application import insight_domain
from app.domain.insight_domain import InsightDomain


class TestInsigDomainService(unittest.TestCase):
    """Test cases for InsightDomainService"""

    def setUp(self):
        self.repository_mock = Mock()
        self.service_mock = insight_domain.Service(self.repository_mock)

    def test_get_all_domains(self):
        """Test the call to the repository to get all domains"""
        # Arrange
        data = [
            {
                "insight_domain_id": 1,
                "releases_id": 1,
                "name": "domain_1",
                "brand": "visa",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
            {
                "insight_domain_id": 2,
                "releases_id": 1,
                "name": "domain_1",
                "brand": "mastercard",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
            {
                "insight_domain_id": 3,
                "releases_id": 1,
                "name": "domain_1",
                "brand": "visa",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-09T10:00:00",
                "deleted_at": "2024-02-01T10:00:00",
            },
        ]
        expected_domains = [
            InsightDomain.from_dict(data[0]),
            InsightDomain.from_dict(data[1]),
            InsightDomain.from_dict(data[2]),
        ]
        self.repository_mock.find_all_by_releases_id.return_value = expected_domains

        # Act
        domains = self.service_mock.get_all_domains(1)

        # Assert
        self.assertEqual(domains, expected_domains)

    def test_create_domain(self):
        """Test the call to the repository to add a domain"""
        # Arrange
        expected_domain_to_add = InsightDomain(
            insight_domain_id=0,
            releases_id=1,
            name="domain_1",
            brand="visa",
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        # Act
        self.service_mock.create_domain(1, "domain_1", "visa")

        # Assert
        self.repository_mock.add.assert_called_once_with(expected_domain_to_add)

    def test_delete_domain(self):
        """Test the call to the repository to delete a domain"""
        # Act
        self.service_mock.delete_domain(1, 1)

        # Assert
        self.repository_mock.remove.assert_called_once_with(1, 1)

    def test_update_domain(self):
        """Test the call to the repository to update a domain"""
        # Arrange
        expected_domain_to_add = InsightDomain(
            insight_domain_id=1,
            releases_id=2,
            name="domain_1",
            brand="mastercard",
            created_at=None,
            updated_at=None,
            deleted_at=None,
        )

        # Act
        self.service_mock.update_domain(1, 2, "domain_1", "mastercard")

        # Assert
        self.repository_mock.update.assert_called_once_with(
            1, 2, expected_domain_to_add
        )
