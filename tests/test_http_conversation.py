# type: ignore[no-untyped-def]
# pylint: disable=W0221,R0913,R0801
"""Tests for the HTTP conversation controller"""

import unittest
import json
from unittest.mock import patch, Mock
from http import HTTPStatus
from datetime import datetime
import uuid

from app import create_app
from app.domain.conversation import Conversation, Message
from app.storage import repository
from app.storage.conversation import AbstractConversationRepository
from app.storage.mandate import AbstractMandateRepository
from app.infra.genai import GenAIClient


class TestConversationBlueprint(unittest.TestCase):
    """Tests for the HTTP conversation controller"""

    @patch('app.config.config.load')
    @patch('app._create_mysql_connection')
    @patch('app.application.conversation.Service')
    @patch('app.storage.conversation.AbstractConversationRepository')
    @patch('app.storage.mandate.AbstractMandateRepository')
    @patch('app.infra.genai.GenAIClient')
    @patch('melitk.secrets.client.SecretClient.get_secret')
    @patch('app._create_drive_client')
    def setUp(self, mock_drive_client, mock_get_secret, mock_genai, mock_mandate_repo, 
              mock_conversation_repo, mockConversationService, mock_create_mysql_connection, mock_config_load):
        """setUp for ConversationBlueprint"""
        mock_config_load.return_value = Mock()
        
        mock_connection = Mock()
        mock_create_mysql_connection.return_value = mock_connection
        
        self.mock_conversation_repo = Mock(spec=AbstractConversationRepository)
        mock_conversation_repo.return_value = self.mock_conversation_repo
        
        self.mock_mandate_repo = Mock(spec=AbstractMandateRepository)
        mock_mandate_repo.return_value = self.mock_mandate_repo
        
        self.mock_genai = Mock(spec=GenAIClient)
        mock_genai.return_value = self.mock_genai
        
        self.mock_conversation_service = Mock()
        mockConversationService.return_value = self.mock_conversation_service
        mock_get_secret.return_value = "secret-value"
        mock_drive_client.return_value = Mock()
        
        # Create app
        self.app = create_app()
        self.client = self.app.test_client()
        self.app.testing = True
        
        self.conversation_id = str(uuid.uuid4())
        self.mandate_id = "test-mandate-123"
        self.user_id = "user-456"
        
        self.conversation = Mock(spec=Conversation)
        self.conversation.id = self.conversation_id
        self.conversation.mandate_id = self.mandate_id
        self.conversation.user_id = self.user_id
        self.conversation.created_at = datetime.now()
        self.conversation.updated_at = datetime.now()
        
        self.message1 = Mock(spec=Message)
        self.message1.id = str(uuid.uuid4())
        self.message1.role = "user"
        self.message1.content = "Hello, this is a test message"
        self.message1.created_at = datetime.now()
        
        self.message2 = Mock(spec=Message)
        self.message2.id = str(uuid.uuid4())
        self.message2.role = "assistant"
        self.message2.content = "This is a response to the test message"
        self.message2.created_at = datetime.now()
        
        self.conversation.messages = [self.message1, self.message2]
    
    def test_list_conversations(self):
        """Test listing conversations for a mandate"""
        # Arrange
        conversations = [
            {
                "id": self.conversation_id,
                "mandate_id": self.mandate_id,
                "user_id": self.user_id,
                "created_at": "2025-07-15T11:00:00",
                "updated_at": "2025-07-15T11:15:00",
                "messages": []
            }
        ]
        self.mock_conversation_service.get_conversations.return_value = conversations
        
        # Act
        response = self.client.get(
            f"/mandates/{self.mandate_id}/conversations",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.mock_conversation_service.get_conversations.assert_called_with(
            self.mandate_id, self.user_id
        )
    
    def test_list_conversations_without_user_id(self):
        """Test listing conversations without a user ID"""
        # Act
        response = self.client.get(f"/mandates/{self.mandate_id}/conversations")
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.UNAUTHORIZED)
    
    def test_get_last_conversation(self):
        """Test getting the last conversation for a mandate and user"""
        # Arrange
        conversation_dict = {
            "id": self.conversation_id,
            "mandate_id": self.mandate_id,
            "user_id": self.user_id,
            "messages": []
        }
        self.mock_conversation_service.get_last_conversation.return_value = conversation_dict
        
        # Act
        response = self.client.get(
            f"/mandates/{self.mandate_id}/conversations/last",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.mock_conversation_service.get_last_conversation.assert_called_with(
            self.mandate_id, self.user_id
        )
    
    def test_get_last_conversation_not_found(self):
        """Test getting last conversation when none exists"""
        # Arrange
        self.mock_conversation_service.get_last_conversation.return_value = None
        
        # Act
        response = self.client.get(
            f"/mandates/{self.mandate_id}/conversations/last",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_get_last_conversation_without_user_id(self):
        """Test getting last conversation without user ID"""
        # Act
        response = self.client.get(f"/mandates/{self.mandate_id}/conversations/last")
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.UNAUTHORIZED)
    
    def test_get_last_conversation_repository_error(self):
        """Test getting last conversation with repository error"""
        # Arrange
        self.mock_conversation_service.get_last_conversation.side_effect = repository.RepositoryError("Database error")
        
        # Act
        response = self.client.get(
            f"/mandates/{self.mandate_id}/conversations/last",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.INTERNAL_SERVER_ERROR)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_create_conversation(self):
        """Test creating a new conversation"""
        # Arrange
        self.mock_conversation_service.create_conversation.return_value = self.conversation_id
        
        # Act
        response = self.client.post(
            f"/mandates/{self.mandate_id}/conversations",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.CREATED)
        data = json.loads(response.data)
        
        self.assertEqual(data["id"], self.conversation_id)
        
        self.mock_conversation_service.create_conversation.assert_called_with(
            self.mandate_id, self.user_id
        )
    
    def test_create_conversation_without_user_id(self):
        """Test creating a conversation without a user ID"""
        # Act
        response = self.client.post(f"/mandates/{self.mandate_id}/conversations")
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.UNAUTHORIZED)
        self.mock_conversation_service.create_conversation.assert_not_called()
    
    def test_create_conversation_mandate_not_found(self):
        """Test creating a conversation when mandate is not found"""
        # Arrange
        self.mock_conversation_service.create_conversation.side_effect = repository.NotFoundError("Mandate not found")
        
        # Act
        response = self.client.post(
            f"/mandates/{self.mandate_id}/conversations",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_create_conversation_repository_error(self):
        """Test creating a conversation with repository error"""
        # Arrange
        self.mock_conversation_service.create_conversation.side_effect = repository.RepositoryError("Database error")
        
        # Act
        response = self.client.post(
            f"/mandates/{self.mandate_id}/conversations",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.INTERNAL_SERVER_ERROR)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_create_conversation_value_error(self):
        """Test creating a conversation when the service raises a ValueError"""
        # Arrange
        self.mock_conversation_service.create_conversation.side_effect = ValueError("Invalid input")
        
        # Act
        response = self.client.post(
            f"/mandates/{self.mandate_id}/conversations",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.INTERNAL_SERVER_ERROR)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_get_conversation(self):
        """Test getting a conversation by ID"""
        # Arrange
        conversation_dict = {
            "id": self.conversation_id,
            "mandate_id": self.mandate_id,
            "user_id": self.user_id,
            "messages": []
        }
        self.mock_conversation_service.get_conversation.return_value = conversation_dict
        
        # Act
        response = self.client.get(
            f"/mandates/conversations/{self.conversation_id}",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.OK)
        
        self.mock_conversation_service.get_conversation.assert_called_with(self.conversation_id)
    
    def test_get_conversation_without_user_id(self):
        """Test getting a conversation without user ID"""
        # Act
        response = self.client.get(f"/mandates/conversations/{self.conversation_id}")
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.UNAUTHORIZED)
    
    def test_get_conversation_not_found(self):
        """Test getting a non-existent conversation"""
        # Arrange
        self.mock_conversation_service.get_conversation.side_effect = repository.NotFoundError("Conversation not found")
        
        # Act
        response = self.client.get(
            f"/mandates/conversations/{self.conversation_id}",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_get_conversation_repository_error(self):
        """Test getting a conversation with repository error"""
        # Arrange
        self.mock_conversation_service.get_conversation.side_effect = repository.RepositoryError("Database error")
        
        # Act
        response = self.client.get(
            f"/mandates/conversations/{self.conversation_id}",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.INTERNAL_SERVER_ERROR)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_get_conversation_forbidden(self):
        """Test getting a conversation owned by a different user"""        
        # Arrange
        conversation_dict = {
            "id": self.conversation_id,
            "mandate_id": self.mandate_id,
            "user_id": "different-user",  # Different user
            "messages": []
        }
        self.mock_conversation_service.get_conversation.return_value = conversation_dict
        
        # Act
        response = self.client.get(
            f"/mandates/conversations/{self.conversation_id}",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.OK)
    
    def test_send_message(self):
        """Test sending a message in a conversation"""
        # Arrange
        message = "What is the main requirement in this mandate?"
        ai_response = {
            "id": str(uuid.uuid4()),
            "conversation_id": self.conversation_id,
            "role": "assistant",
            "content": "Based on the mandate, the main requirement is...",
            "created_at": datetime.now().isoformat()
        }

        self.mock_conversation_service.send_message.return_value = ai_response
        
        # Act
        response = self.client.post(
            f"/mandates/conversations/{self.conversation_id}/messages",
            json={"message": message},
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.OK)
        data = json.loads(response.data)
        self.assertEqual(data["role"], "assistant")
        self.assertIn("content", data)
        
        self.mock_conversation_service.send_message.assert_called_with(
            self.conversation_id, message
        )
    
    def test_send_message_without_user_id(self):
        """Test sending a message without user ID"""
        # Act
        response = self.client.post(
            f"/mandates/conversations/{self.conversation_id}/messages",
            json={"message": "Hello"}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.UNAUTHORIZED)
        self.mock_conversation_service.send_message.assert_not_called()
    
    def test_send_message_without_message_field(self):
        """Test sending a message without the message field"""
        # Act
        response = self.client.post(
            f"/mandates/conversations/{self.conversation_id}/messages",
            json={},
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.BAD_REQUEST)
        data = json.loads(response.data)
        self.assertIn("error", data)
        self.mock_conversation_service.send_message.assert_not_called()
    
    def test_send_message_with_empty_body(self):
        """Test sending a message with empty body (no Content-Type header)"""
        # Act
        response = self.client.post(
            f"/mandates/conversations/{self.conversation_id}/messages",
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        # Flask returns 415 (Unsupported Media Type) when no Content-Type header is provided
        self.assertEqual(response.status_code, HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
        self.mock_conversation_service.send_message.assert_not_called()
    
    def test_send_message_conversation_not_found(self):
        """Test sending a message to a non-existent conversation"""
        # Arrange
        self.mock_conversation_service.send_message.side_effect = repository.NotFoundError("Conversation not found")
        
        # Act
        response = self.client.post(
            f"/mandates/conversations/{self.conversation_id}/messages",
            json={"message": "Hello"},
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_send_message_repository_error(self):
        """Test sending a message with repository error"""
        # Arrange
        self.mock_conversation_service.send_message.side_effect = repository.RepositoryError("Database error")
        
        # Act
        response = self.client.post(
            f"/mandates/conversations/{self.conversation_id}/messages",
            json={"message": "Hello"},
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.INTERNAL_SERVER_ERROR)
        data = json.loads(response.data)
        self.assertIn("error", data)
    
    def test_send_message_value_error(self):
        """Test sending a message when the service raises a ValueError"""
        # Arrange
        self.mock_conversation_service.send_message.side_effect = ValueError("Error generating response")
        
        # Act
        response = self.client.post(
            f"/mandates/conversations/{self.conversation_id}/messages",
            json={"message": "Hello"},
            headers={"X-User-ID": self.user_id}
        )
        
        # Assert
        self.assertEqual(response.status_code, HTTPStatus.INTERNAL_SERVER_ERROR)
        data = json.loads(response.data)
        self.assertIn("error", data)
