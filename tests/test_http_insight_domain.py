# type: ignore[no-untyped-def]
# pylint: disable=W0221,R0913
"""Test cases for InsightDomainBlueprint"""

import unittest
import json
from unittest.mock import patch, Mock
from app import create_app
from app.storage import repository


class TestInsightDomainBlueprint(unittest.TestCase):
    """Test cases for InsightDomainBlueprint"""

    @patch('app.config.config.load')
    @patch('app._create_mysql_connection')
    @patch('app.application.insight_domain.Service')
    @patch('melitk.secrets.client.SecretClient.get_secret')
    @patch('app._create_drive_client')
    def setUp(self, mock_drive_client, mock_secret_client, mockInsightDomainService, mock_create_mysql_connection, mock_config_load):
        """setUp for InsightDomainBlueprint"""

        # Mock dependencies
        mock_config_load.return_value = Mock()

        mock_connection = Mock()
        mock_create_mysql_connection.return_value = mock_connection

        self.mock_insight_domain_service = Mock()
        mockInsightDomainService.return_value = self.mock_insight_domain_service

        mock_secret_client.return_value = "secret-value"
        mock_drive_client.return_value = Mock()

        # Create app
        self.app = create_app()

        self.client = self.app.test_client()
        self.app.testing = True

    def test_list_all_success(self):
        """Test to get all insight domains successfully"""
        # Arrange
        self.mock_insight_domain_service.get_all_domains.return_value = [
            {"id": 1, "name": "Domain 1"},
            {"id": 2, "name": "Domain 2"},
        ]

        # Act
        response = self.client.get('mandates/releases/1/domains')

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [
            {"id": 1, "name": "Domain 1"},
            {"id": 2, "name": "Domain 2"},
        ])

    def test_list_all_not_found(self):
        """Test list_all insight domains when are not found"""
        # Arrange
        self.mock_insight_domain_service.get_all_domains.return_value = []

        # Act
        response = self.client.get('mandates/releases/1/domains')

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [])

    def test_list_all_server_error(self):
        """Test list_all insight domains when there is a server error"""
        # Arrange
        self.mock_insight_domain_service.get_all_domains.side_effect = repository.RepositoryError

        # Act
        response = self.client.get('mandates/releases/1/domains')

        # Assert
        self.assertEqual(response.status_code, 500)

    def test_create_success(self):
        """Test to create a new insight domain successfully"""
        # Arrange
        self.mock_insight_domain_service.create_domain.return_value = 1

        # Act
        response = self.client.post('mandates/releases/1/domains', json={"name": "Domain 1", "brand": "visa"})

        # Assert
        self.assertEqual(response.status_code, 201)
        self.assertEqual(json.loads(response.data.decode('utf-8').rstrip('\n')), {"id": 1})

    def test_create_error(self):
        """Test to create a new insight domain when there is an error"""
        # Arrange
        self.mock_insight_domain_service.create_domain.side_effect = repository.RepositoryError

        # Act
        response = self.client.post('mandates/releases/1/domains', json={"name": "Domain 1"})

        # Assert
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.data.decode('utf-8'), "")

    def test_remove_success(self):
        """Test to remove an insight domain successfully"""
        # Act
        response = self.client.delete('mandates/releases/1/domains/2')

        # Assert
        self.assertEqual(response.status_code, 200)

    def test_remove_not_found(self):
        """Test to remove an insight domain when it is not found"""
        # Arrange
        self.mock_insight_domain_service.delete_domain.side_effect = repository.NotFoundError

        # Act
        response = self.client.delete('mandates/releases/1/domains/2')

        # Assert
        self.assertEqual(response.status_code, 404)

    def test_remove_server_error(self):
        """Test to remove an insight domain when there is a server error"""
        # Arrange
        self.mock_insight_domain_service.delete_domain.side_effect = repository.RepositoryError

        # Act
        response = self.client.delete('mandates/releases/1/domains/2')

        # Assert
        self.assertEqual(response.status_code, 500)


if __name__ == '__main__':
    unittest.main()
