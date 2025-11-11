# type: ignore[no-untyped-def]
# pylint: disable=R0801
"""Test the Conversation Service class"""

import uuid
import unittest
import datetime as dt
from unittest.mock import Mock, patch

from app.domain.mandate import Mandate
from app.infra.genai import GenAIClient
from app.domain.conversation import Conversation
from app.storage.repository import NotFoundError
from app.application.conversation import Service
from app.storage.mandate import AbstractMandateRepository
from app.storage.conversation import AbstractConversationRepository


class TestConversationService(unittest.TestCase):
    """Test the Conversation Service class"""

    def setUp(self):
        self.conversation_repository = Mock(spec=AbstractConversationRepository)
        self.mandate_repository = Mock(spec=AbstractMandateRepository)
        self.genai_client = Mock(spec=GenAIClient)

        self.service = Service(
            conversation_repository=self.conversation_repository,
            mandate_repository=self.mandate_repository,
            genai_client=self.genai_client
        )
        
        self.mandate_id = "test-mandate-123"
        self.user_id = "user-456"
        self.conversation_id = str(uuid.uuid4())
        self.current_time = dt.datetime.now(dt.timezone.utc)
        
        self.mandate = Mandate(
            id=self.mandate_id,
            brand="Mastercard",
            file_name="Test Mandate",
            file_url="https://example.com/mandates/test.pdf",
            file_content="This is the content of the test mandate document.",
            created_at=self.current_time,
            updated_at=self.current_time,
            last_analyzed_at=self.current_time,
            release_id="1"
        )
        
        self.conversation = Conversation(
            id=self.conversation_id,
            mandate_id=self.mandate_id,
            user_id=self.user_id,
            messages=[],
            created_at=self.current_time,
            updated_at=self.current_time
        )

    def test_create_conversation(self):
        """Test creating a new conversation"""
        # Arrange
        self.mandate_repository.find_by_id.return_value = self.mandate
        self.conversation_repository.add.return_value = self.conversation_id
        
        # Act
        result = self.service.create_conversation(self.mandate_id, self.user_id)
        
        # Assert
        self.assertEqual(result, self.conversation_id)
        self.mandate_repository.find_by_id.assert_called_once_with(self.mandate_id)
        self.conversation_repository.add.assert_called_once()

    def test_create_conversation_fails_when_mandate_not_found(self):
        """Test creating a conversation fails when mandate not found"""
        # Arrange
        self.mandate_repository.find_by_id.side_effect = NotFoundError(f"Mandate {self.mandate_id} not found")
        
        # Act & Assert
        with self.assertRaises(ValueError):
            self.service.create_conversation(self.mandate_id, self.user_id)
            
        self.mandate_repository.find_by_id.assert_called_once_with(self.mandate_id)
        self.conversation_repository.add.assert_not_called()

    def test_get_conversation(self):
        """Test getting a conversation by ID"""
        # Arrange
        self.conversation_repository.find_by_id.return_value = self.conversation
        
        # Act
        result = self.service.get_conversation(self.conversation_id)
        
        # Assert
        self.assertEqual(result, self.conversation.to_dict())
        self.conversation_repository.find_by_id.assert_called_once_with(self.conversation_id)

    def test_get_conversation_not_found(self):
        """Test retrieving a non-existent conversation"""
        # Arrange
        self.conversation_repository.find_by_id.return_value = None
        
        # Act
        result = self.service.get_conversation(self.conversation_id)
        
        # Assert
        self.assertIsNone(result)
        self.conversation_repository.find_by_id.assert_called_once_with(self.conversation_id)

    def test_get_conversations(self):
        """Test getting conversations for a mandate and user"""
        # Arrange
        conversations = [self.conversation]
        self.conversation_repository.find_by_mandate_and_user.return_value = conversations
        
        # Act
        result = self.service.get_conversations(self.mandate_id, self.user_id)
        
        # Assert
        self.assertEqual(result, conversations)
        self.conversation_repository.find_by_mandate_and_user.assert_called_once_with(
            self.mandate_id, self.user_id
        )

    def test_get_last_conversation(self):
        """Test getting the last conversation for a mandate and user"""
        # Arrange
        conversation = Conversation(
            id=self.conversation_id,
            mandate_id=self.mandate_id,
            user_id=self.user_id,
            messages=[],
            created_at=self.current_time,
            updated_at=self.current_time
        )
        expected_dict = conversation.to_dict()
        self.conversation_repository.find_by_mandate_and_user.return_value = [conversation]
        
        # Act
        result = self.service.get_last_conversation(self.mandate_id, self.user_id)
        
        # Assert
        self.assertEqual(result, expected_dict)
        self.conversation_repository.find_by_mandate_and_user.assert_called_once_with(
            self.mandate_id, self.user_id
        )

    def test_get_last_conversation_not_found(self):
        """Test getting the last conversation when none exists"""
        # Arrange
        self.conversation_repository.find_by_mandate_and_user.return_value = []
        
        # Act
        result = self.service.get_last_conversation(self.mandate_id, self.user_id)
        
        # Assert
        self.assertIsNone(result)
        self.conversation_repository.find_by_mandate_and_user.assert_called_once_with(
            self.mandate_id, self.user_id
        )

    def test_send_message(self):
        """Test sending a message in a conversation and getting AI response"""
        # Arrange
        user_question = "What is the purpose of this mandate?"
        ai_response = "This mandate outlines the requirements for compliance."
        message_id = "mock-message-id"
        
        conversation = Conversation(
            id=self.conversation_id,
            mandate_id=self.mandate_id,
            user_id=self.user_id,
            messages=[],
            created_at=self.current_time,
            updated_at=self.current_time
        )
        
        self.conversation_repository.find_by_id.return_value = conversation
        self.mandate_repository.find_by_id.return_value = self.mandate
        self.genai_client.generate_response.return_value = {
            "content": [{"text": ai_response}]
        }
        
        # Act
        with patch('uuid.uuid4', return_value=Mock(hex=message_id)), \
             patch('datetime.datetime', Mock(now=Mock(return_value=self.current_time))):
            result = self.service.send_message(self.conversation_id, user_question)
        
        # Assert
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("content"), ai_response)
        self.assertEqual(result.get("role"), "assistant")
        self.conversation_repository.find_by_id.assert_called_once_with(self.conversation_id)
        self.mandate_repository.find_by_id.assert_called_once_with(self.mandate_id)
        self.genai_client.generate_response.assert_called_once()
        self.conversation_repository.update.assert_called_once()

    def test_send_message_conversation_not_found(self):
        """Test sending a message fails when conversation not found"""
        # Arrange
        user_question = "What is the purpose of this mandate?"
        self.conversation_repository.find_by_id.side_effect = NotFoundError("Conversation not found")
        
        # Act & Assert
        with self.assertRaises(NotFoundError):
            self.service.send_message(self.conversation_id, user_question)
            
        self.conversation_repository.find_by_id.assert_called_once_with(self.conversation_id)
        self.mandate_repository.find_by_id.assert_not_called()
        self.genai_client.generate_response.assert_not_called()
        self.conversation_repository.update.assert_not_called()

    def test_send_message_mandate_not_found(self):
        """Test sending a message fails when mandate not found"""
        # Arrange
        user_question = "What is the purpose of this mandate?"
        self.conversation_repository.find_by_id.return_value = self.conversation
        self.mandate_repository.find_by_id.side_effect = NotFoundError("Mandate not found")
        
        # Act & Assert
        with self.assertRaises(NotFoundError):
            self.service.send_message(self.conversation_id, user_question)
            
        self.conversation_repository.find_by_id.assert_called_once_with(self.conversation_id)
        self.mandate_repository.find_by_id.assert_called_once_with(self.mandate_id)
        self.genai_client.generate_response.assert_not_called()
        self.conversation_repository.update.assert_not_called()

    def test_send_message_ai_error(self):
        """Test handling AI error when sending a message"""
        # Arrange
        user_question = "What is the purpose of this mandate?"
        ai_error_msg = "API Error"
        
        self.conversation_repository.find_by_id.return_value = self.conversation
        self.mandate_repository.find_by_id.return_value = self.mandate
        self.genai_client.generate_response.side_effect = Exception(ai_error_msg)
        
        # Act & Assert
        with self.assertRaises(Exception) as context:
            self.service.send_message(self.conversation_id, user_question)
            
        # Check that the error contains our message, but don't require exact equality
        self.assertIn(ai_error_msg, str(context.exception))
        self.conversation_repository.find_by_id.assert_called_once_with(self.conversation_id)
        self.mandate_repository.find_by_id.assert_called_once_with(self.mandate_id)
        self.genai_client.generate_response.assert_called_once()
        self.conversation_repository.update.assert_not_called()
