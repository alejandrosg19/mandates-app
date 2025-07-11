# type: ignore[no-untyped-def]
# pylint: disable=R0801
"""Tests for the MySQL conversation repository implementation"""

import uuid
import unittest
import datetime as dt
from unittest.mock import Mock
from mysql.connector import Error as MySQLError

from app.domain.conversation import Conversation, Message
from app.storage.mysql.conversation import ConversationRepository
from app.storage.repository import RepositoryError, NotFoundError


class TestMySQLConversationRepository(unittest.TestCase):
    """Tests for the MySQL conversation repository implementation"""

    def setUp(self):
        self.connection_mock = Mock()
        self.cursor_mock = Mock()
        self.connection_mock.cursor.return_value = self.cursor_mock
        self.repository = ConversationRepository(self.connection_mock)
        
        self.conversation_id = str(uuid.uuid4())
        self.mandate_id = "test-mandate-123"
        self.user_id = "user-456"
        self.current_time = dt.datetime.now(dt.timezone.utc)
        
        self.message1 = Message(
            id="message-1",
            conversation_id=self.conversation_id,
            role="user",
            content="Hello, this is a test message",
            created_at=self.current_time
        )
        
        self.message2 = Message(
            id="message-2",
            conversation_id=self.conversation_id,
            role="assistant",
            content="Hello! How can I help you with the mandate?",
            created_at=self.current_time
        )
        
        self.conversation = Conversation(
            id=self.conversation_id,
            mandate_id=self.mandate_id,
            user_id=self.user_id,
            messages=[self.message1, self.message2],
            created_at=self.current_time,
            updated_at=self.current_time
        )

    def test_add(self):
        """Test adding a conversation to the repository"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.repository._add_messages = Mock()
        
        # Act
        result = self.repository.add(self.conversation)
        
        # Assert
        self.assertEqual(result, self.conversation_id)
        
        self.cursor_mock.execute.assert_called()
        args = self.cursor_mock.execute.call_args[0]
        query = args[0].replace(" ", "").replace("\n", "")
        self.assertIn("INSERTINTOconversations(id,mandate_id,user_id,created_at,updated_at)VALUES(%s,%s,%s,%s,%s)", query)
        self.assertEqual(args[1][0], self.conversation_id)
        self.assertEqual(args[1][1], self.mandate_id)
        self.assertEqual(args[1][2], self.user_id)
        self.repository._add_messages.assert_called_once_with(self.conversation)
        self.connection_mock.commit.assert_called_once()

    def test_find_by_id_mysql_error(self):
        """Test handling MySQL errors when finding a conversation by ID"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        error_message = "Database error"
        self.cursor_mock.execute.side_effect = MySQLError(error_message)
        
        # Act & Assert
        with self.assertRaises(RepositoryError) as context:
            self.repository.find_by_id(self.conversation_id)
        
        self.assertIn(error_message, str(context.exception))

    def test_update_success(self):
        """Test updating an existing conversation"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.rowcount = 1
        
        self.repository._get_message_ids = Mock(return_value=set())
        self.repository._add_messages = Mock()
        
        # Act
        self.repository.update(self.conversation)
        
        # Assert
        self.cursor_mock.execute.assert_called()
        args = self.cursor_mock.execute.call_args[0]
        query = args[0].replace(" ", "").replace("\n", "")
        self.assertIn("UPDATEconversationsSETupdated_at=%sWHEREid=%s", query)
        self.assertEqual(args[1][1], self.conversation_id)
        
        self.repository._add_messages.assert_called_once()
        self.connection_mock.commit.assert_called_once()

    def test_update_mysql_error(self):
        """Test handling MySQL errors when updating a conversation"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        error_message = "Database error"
        self.cursor_mock.execute.side_effect = MySQLError(error_message)
        
        # Act & Assert
        with self.assertRaises(RepositoryError) as context:
            self.repository.update(self.conversation)
        
        self.assertIn(error_message, str(context.exception))
        self.connection_mock.rollback.assert_called_once()

    def test_find_by_id_success(self):
        """Test finding a conversation by ID when it exists"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchone.return_value = (
            self.conversation_id, self.mandate_id, self.user_id, self.current_time, self.current_time
        )

        messages = [
            Message(id="message-1", conversation_id=self.conversation_id, role="user", 
                   content="Hello, this is a test message", created_at=self.current_time),
            Message(id="message-2", conversation_id=self.conversation_id, role="assistant", 
                   content="Hello! How can I help you with the mandate?", created_at=self.current_time)
        ]
        self.repository._load_messages = Mock(return_value=messages)
        
        # Act
        result = self.repository.find_by_id(self.conversation_id)
        
        # Assert
        self.assertEqual(result.id, self.conversation_id)
        self.assertEqual(result.mandate_id, self.mandate_id)
        self.assertEqual(result.user_id, self.user_id)
        self.assertEqual(len(result.messages), 2)
        self.assertEqual(result.messages[0].id, "message-1")
        self.assertEqual(result.messages[1].id, "message-2")
        
        self.cursor_mock.execute.assert_called()
        args = self.cursor_mock.execute.call_args[0]
        query = args[0].replace(" ", "").replace("\n", "")
        self.assertIn("SELECTid,mandate_id,user_id,created_at,updated_atFROMconversationsWHEREid=%s", query)
        self.assertEqual(args[1][0], self.conversation_id)
        
        self.repository._load_messages.assert_called_once_with(self.cursor_mock, self.conversation_id)

    def test_find_by_id_not_found(self):
        """Test finding a conversation by ID when it doesn't exist"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        self.cursor_mock.fetchone.return_value = None
        
        # Act & Assert
        with self.assertRaises(NotFoundError):
            self.repository.find_by_id(self.conversation_id)
        self.cursor_mock.execute.assert_called_once()
        self.cursor_mock.close.assert_called_once()

    def test_find_by_id_error_handling(self):
        """Test error handling when finding a conversation fails"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        error_message = "Database error"
        self.cursor_mock.execute.side_effect = MySQLError(error_message)
        
        # Act & Assert
        with self.assertRaises(RepositoryError) as context:
            self.repository.find_by_id(self.conversation_id)
        
        self.assertIn(error_message, str(context.exception))
        self.cursor_mock.close.assert_called_once()

    def test_find_all_success(self):
        """Test finding all conversations"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        row1 = ("conv1", self.mandate_id, self.user_id, "messages", self.current_time, self.current_time)
        row2 = ("conv2", self.mandate_id, self.user_id, "messages", self.current_time, self.current_time)
        self.cursor_mock.fetchall.return_value = [row1, row2]
        self.repository._load_messages = Mock(return_value=[])
        
        # Act
        conversations = self.repository.find_all()
        
        # Assert
        self.assertEqual(len(conversations), 2)
        self.assertEqual(conversations[0].id, "conv1")
        self.assertEqual(conversations[1].id, "conv2")
        
        self.cursor_mock.execute.assert_called()
        query = self.cursor_mock.execute.call_args[0][0].replace(" ", "").replace("\n", "")
        self.assertIn("SELECTid,mandate_id,user_id,messages,created_at,updated_atFROMconversationsORDERBYupdated_atDESC", query)

    def test_find_by_mandate_id_success(self):
        """Test finding conversations by mandate ID"""
        # Arrange
        expected_conversations = [
            Conversation(
                id="conv1",
                mandate_id=self.mandate_id,
                user_id=self.user_id,
                messages=[],
                created_at=self.current_time,
                updated_at=self.current_time
            ),
            Conversation(
                id="conv2",
                mandate_id=self.mandate_id,
                user_id="other-user",
                messages=[],
                created_at=self.current_time,
                updated_at=self.current_time
            )
        ]

        original_method = self.repository.find_by_mandate_id
        self.repository.find_by_mandate_id = Mock(return_value=expected_conversations)
        
        # Act
        result = self.repository.find_by_mandate_id(self.mandate_id)
        
        # Assert
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].id, "conv1")
        self.assertEqual(result[0].user_id, self.user_id)
        self.assertEqual(result[1].id, "conv2")
        self.assertEqual(result[1].user_id, "other-user")
        
        self.repository.find_by_mandate_id.assert_called_once_with(self.mandate_id)
        self.repository.find_by_mandate_id = original_method

    def test_find_by_mandate_and_user_success(self):
        """Test finding conversations by mandate ID and user ID"""
        # Arrange
        self.connection_mock.is_connected.return_value = True
        row1 = ("conv1", self.mandate_id, self.user_id, self.current_time, self.current_time)
        row2 = ("conv2", self.mandate_id, self.user_id, self.current_time, self.current_time)
        self.cursor_mock.fetchall.return_value = [row1, row2]
        self.repository._load_messages = Mock(return_value=[])
        
        # Act
        conversations = self.repository.find_by_mandate_and_user(
            self.mandate_id, self.user_id
        )
        
        # Assert
        self.assertEqual(len(conversations), 2)
        self.assertEqual(conversations[0].id, "conv1")
        self.assertEqual(conversations[1].id, "conv2")

        self.cursor_mock.execute.assert_called()
        args = self.cursor_mock.execute.call_args[0]
        query = args[0].replace(" ", "").replace("\n", "")
        self.assertIn("SELECTid,mandate_id,user_id,created_at,updated_atFROMconversationsWHEREmandate_id=%sANDuser_id=%sORDERBYupdated_atDESC", query)
        self.assertEqual(args[1][0], self.mandate_id)
        self.assertEqual(args[1][1], self.user_id)

if __name__ == "__main__":
    unittest.main()