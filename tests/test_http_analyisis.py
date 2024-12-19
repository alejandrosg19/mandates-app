# type: ignore[no-untyped-def]
# pylint: disable=W0221,R0913
"""Test cases for InsightDomainBlueprint"""

import unittest
from unittest.mock import patch, Mock
from app import create_app
from app.storage import repository


class TestAnalysisBlueprint(unittest.TestCase):
    """Test cases for AnaysisBlueprint"""

    @patch('app.config.config.load')
    @patch('app._create_mysql_connection')
    @patch('app.application.analysis.Service')
    @patch('melitk.secrets.client.SecretClient.get_secret')
    @patch('app._create_drive_client')
    def setUp(self, mock_drive_client, mock_get_secret, mockAnaysisService, mock_create_mysql_connection, mock_config_load):
        """setUp for AnaysisBlueprint"""

        # Mock dependencies
        mock_config_load.return_value = Mock()

        mock_connection = Mock()
        mock_create_mysql_connection.return_value = mock_connection

        self.mock_analysis_service = Mock()
        mockAnaysisService.return_value = self.mock_analysis_service

        mock_get_secret.return_value = "secret-value"
        mock_drive_client.return_value = Mock()

        # Create app
        self.app = create_app()

        self.client = self.app.test_client()
        self.app.testing = True

    def test_list_all_analysis_success(self):
        """Test to get all analysis successfully"""
        # Arrange
        self.mock_analysis_service.get_all_analysis.return_value = [
            {"id": 1, "name": "analysis 1"},
            {"id": 2, "name": "analysis 2"},
        ]

        # Act
        response = self.client.get('mandates/releases/1/analyses')

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [
            {"id": 1, "name": "analysis 1"},
            {"id": 2, "name": "analysis 2"},
        ])

    def test_list_all_server_error(self):
        """Test list_all analysis when there is a server error"""
        # Arrange
        self.mock_analysis_service.get_all_analysis.side_effect = repository.RepositoryError

        # Act
        response = self.client.get('mandates/releases/1/analyses')

        # Assert
        self.assertEqual(response.status_code, 500)

    def test_get_latest_analysis_success(self):
        """Test to get latest analysis successfully"""
        # Arrange
        self.mock_analysis_service.get_last_analysis.return_value = {"id": 1, "name": "analysis 1"}

        # Act
        response = self.client.get('mandates/releases/1/analyses/latest')

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"id": 1, "name": "analysis 1"})

    def test_get_latest_server_error(self):
        """Test get latest analysis when there is a server error"""
        # Arrange
        self.mock_analysis_service.get_last_analysis.side_effect = repository.RepositoryError

        # Act
        response = self.client.get('mandates/releases/1/analyses/latest')

        # Assert
        self.assertEqual(response.status_code, 500)

    def test_get_analysis_success(self):
        """Test to get all analysis successfully"""
        # Arrange
        self.mock_analysis_service.get_analysis_by_id_and_releases_id.return_value = {"id": 2, "name": "analysis 2"}

        # Act
        response = self.client.get('mandates/releases/1/analyses/2')

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"id": 2, "name": "analysis 2"})

    def test_get_analysis_server_error(self):
        """Test to get all analysis when there is a server error"""
        # Arrange
        self.mock_analysis_service.get_analysis_by_id_and_releases_id.side_effect = repository.RepositoryError

        # Act
        response = self.client.get('mandates/releases/1/analyses/2')

        # Assert
        self.assertEqual(response.status_code, 500)

    def test_remove_success(self):
        """Test to remove an analysis successfully"""
        # Act
        response = self.client.delete('mandates/releases/1/analyses/2')

        # Assert
        self.assertEqual(response.status_code, 200)

    def test_remove_not_found(self):
        """Test to remove an release when it is not found"""
        # Arrange
        self.mock_analysis_service.delete_analysis.side_effect = repository.NotFoundError

        # Act
        response = self.client.delete('mandates/releases/1/analyses/2')

        # Assert
        self.assertEqual(response.status_code, 404)

    def test_remove_server_error(self):
        """Test to remove an release when there is a server error"""
        # Arrange
        self.mock_analysis_service.delete_analysis.side_effect = repository.RepositoryError

        # Act
        response = self.client.delete('mandates/releases/1/analyses/2')

        # Assert
        self.assertEqual(response.status_code, 500)
