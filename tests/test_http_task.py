# type: ignore[no-untyped-def]
# pylint: disable=W0221
"""Test cases for TaskBlueprint"""

import unittest
from unittest.mock import patch, Mock
from http import HTTPStatus as http_status
from melitk.workqueues import worker

from app import create_app


class TestTaskBlueprint(unittest.TestCase):
    """Test cases for TaskBlueprint"""

    @patch("app.config.config.load")
    @patch("app._create_mysql_connection")
    @patch("melitk.secrets.client.SecretClient.get_secret")
    @patch("app._create_drive_client")
    def setUp(
        self,
        mock_drive_client,
        mock_get_secret,
        mock_mysql_connection,
        mock_config_load,
    ):
        mock_config_load.return_value = Mock()
        mock_mysql_connection.return_value = Mock()

        mock_get_secret.return_value = "secret-value"
        mock_drive_client.return_value = Mock()

        app = create_app()

        app.testing = True
        self.client = app.test_client()

    @patch.object(worker.WQWorker, "build_accept_task_assignment")
    def test_accept_task_success(self, mock_worker):
        """Test /accept-task endpoint"""
        # Arrange
        mock_worker.build_accept_task_assignment()

        # Act
        response = self.client.post(
            "/accept-task", json={"task_token": "123", "input": {"releases_id": 1}}
        )

        # Assert
        self.assertEqual(response.status_code, http_status.OK)

    def test_accept_task_fails(self):
        """Test /accept-task endpoint for internal server error"""
        # Arrange

        # Act
        response = self.client.post(
            "/accept-task", json={"task_token": "123", "input": {"releases_id": 1}}
        )

        # Assert
        self.assertEqual(response.status_code, http_status.BAD_REQUEST)

    @patch("app.infra.mastercard.upload_files")
    def test_download_files_mastercard(self, mock_upload_files):
        """Test /download-files endpoint for mastercard"""
        # Arrange
        mock_upload_files.return_value = None

        # Act
        response = self.client.post("/download-files?card-network-name=mastercard")

        # Assert
        self.assertEqual(response.status_code, http_status.NO_CONTENT)

    @patch("app.infra.visa.upload_files")
    def test_download_files_visa(self, mock_upload_files):
        """Test /download-files endpoint for visa"""
        # Arrange
        mock_upload_files.return_value = None

        # Act
        response = self.client.post("/download-files?card-network-name=visa")

        # Assert
        self.assertEqual(response.status_code, http_status.NO_CONTENT)

    def test_download_files_fails(self):
        """Test /download-files for internal server error"""
        # Arrange

        # Act
        response = self.client.post("/download-files?card-network-name=visa")

        # Assert
        self.assertEqual(response.status_code, http_status.INTERNAL_SERVER_ERROR)
