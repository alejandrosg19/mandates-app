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
    def setUp(self, mock_mysql_connection, mock_config_load):
        mock_config_load.return_value = Mock()
        mock_mysql_connection.return_value = Mock()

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
        """Test /accept-task endpoint"""
        # Arrange

        # Act
        response = self.client.post(
            "/accept-task", json={"task_token": "123", "input": {"releases_id": 1}}
        )

        # Assert
        self.assertEqual(response.status_code, http_status.BAD_REQUEST)
