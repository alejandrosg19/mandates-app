# type: ignore[no-untyped-def]
# pylint: disable=W0622,C0103,W0221,R0913
"""Test cases for ChatBlueprint"""

import unittest
from unittest.mock import patch, Mock
from app import create_app
from app.infra.assistants import AIAssistantError


class TestChatBlueprint(unittest.TestCase):
    """Test cases for QuestionBlueprint"""

    @patch('app.config.config.load')
    @patch('app._create_mysql_connection')
    @patch('app.infra.assistants.AIAssistant')
    @patch('melitk.secrets.client.SecretClient.get_secret')
    @patch('app._create_drive_client')
    def setUp(self, mock_drive_client, mock_get_secret, mock_assistant, mock_create_mysql_connection, mock_config_load):
        """setUp for InsightDomainBlueprint"""

        mock_config_load.return_value = Mock()

        mock_connection = Mock()
        mock_create_mysql_connection.return_value = mock_connection

        self.mock_assistant = Mock()
        mock_assistant.return_value = self.mock_assistant

        mock_get_secret.return_value = "secret-value"
        mock_drive_client.return_value = Mock()

        self.app = create_app()

        self.client = self.app.test_client()
        self.app.testing = True

    def test_chat_success(self):
        """Test chat successfully"""
        # Arrange
        self.mock_assistant.chat.return_value = "answer"

        # Act
        response = self.client.post(
            "mandates/conversations/id/chat",
            json={
                "message": "message"
            })

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"message": "answer"})

    def test_chat_error(self):
        """Test chat when unexpected error"""
        # Arrange
        self.mock_assistant.chat.side_effect = AIAssistantError

        # Act
        response = self.client.post(
            "mandates/conversations/id/chat",
            json={
                "message": "message"
            }
        )

        # Assert
        self.assertEqual(response.status_code, 500)

    def test_create_conversation_success(self):
        """Test to create a new question successfully"""
        # Arrange
        self.mock_assistant.create_conversation.return_value = "conversation_id"

        # Act
        response = self.client.post("mandates/conversations", json={"domain_name": "domain"})

        # Assert
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json, {"conversation_id": "conversation_id"})

    def test_create_conversation_error(self):
        """Test to create a new question when there is an error"""
        # Arrange
        self.mock_assistant.create_conversation.side_effect = AIAssistantError

        # Act
        response = self.client.post("mandates/conversations", json={"domain_name": "domain"})

        # Assert
        self.assertEqual(response.status_code, 500)


if __name__ == '__main__':
    unittest.main()
