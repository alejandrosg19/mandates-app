# type: ignore[misc]
# pylint: disable=C0103, W0622
"""Implementation of the AbstractConversationRepository for MySQL"""

from mysql import connector
from typing import List, Optional
from typing_extensions import override
import datetime as dt
from melitk import logging as meli_logging


from app.domain.conversation import Conversation, Message
from app.storage.conversation import AbstractConversationRepository
from app.storage import repository

logger = meli_logging.getLogger(__name__)

class ConversationRepository(AbstractConversationRepository):
    """Implements AbstractConversationRepository to manipulate conversations in a MySQL database"""
    
    def __init__(self, connection: connector.MySQLConnection):
        """Creates a new ConversationRepository for MySQL database"""
        self.connection = connection
    
    @override
    def add(self, conversation: Conversation) -> int:
        """Add a new conversation to the repository"""
        cursor = None
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """INSERT INTO conversations 
                      (id, mandate_id, user_id, created_at, updated_at)
                      VALUES (%s, %s, %s, %s, %s)"""
            cursor.execute(
                query,
                (
                    conversation.id,
                    conversation.mandate_id,
                    conversation.user_id,
                    conversation.created_at,
                    conversation.updated_at
                )
            )

            if conversation.messages:
                self._add_messages(conversation)
            
            self.connection.commit()

            return conversation.id
        except connector.Error as mysql_error:
            if self.connection.is_connected():
                self.connection.rollback()
            raise repository.RepositoryError(
                f"Could not create conversation: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
    
    @override
    def update(self, conversation: Conversation) -> None:
        """Update an existing conversation"""
        cursor = None
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """UPDATE conversations
                      SET updated_at = %s
                      WHERE id = %s"""
            now = dt.datetime.now(dt.timezone.utc)
            cursor.execute(
                query,
                (
                    now,
                    conversation.id
                )
            )
            if cursor.rowcount == 0:
                raise repository.NotFoundError(
                    f"no conversation with id={conversation.id} was found"
                )
            
            existing_message_ids = self._get_message_ids(cursor, conversation.id)
            
            new_messages = [msg for msg in conversation.messages if msg.id not in existing_message_ids]
            
            if new_messages:
                self._add_messages(cursor, new_messages, conversation.id)
            
            self.connection.commit()

        except connector.Error as mysql_error:
            if self.connection.is_connected():
                self.connection.rollback()
            raise repository.RepositoryError(
                f"Could not update conversation: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
    
    @override
    def find_all(self) -> List[Conversation]:
        """Find all conversations in the repository"""
        cursor = None
        conversations = []
        
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """SELECT id, mandate_id, user_id, messages, created_at, updated_at
                      FROM conversations
                      ORDER BY updated_at DESC"""
            cursor.execute(query)

            all_rows = cursor.fetchall()

            if all_rows is None:
                return []

            conversations = [
                Conversation(
                    id,
                    mandate_id,
                    user_id,
                    self._load_messages(cursor, id),
                    created_at,
                    updated_at
                ) for id, mandate_id, user_id, messages, created_at, updated_at in all_rows
            ]
            
            return conversations
            
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                f"Could not find conversations: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
            
            return conversations
        
    @override
    def find_by_id(self, conversation_id: str) -> Conversation:
        """Find a conversation by ID in the repository"""
        cursor = None
        
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """SELECT id, mandate_id, user_id, created_at, updated_at
                      FROM conversations
                      WHERE id = %s"""
            cursor.execute(query, (conversation_id,))
            
            row = cursor.fetchone()
            
            if not row:
                raise repository.NotFoundError(
                    f"Conversation with id={conversation_id} was not found"
                )

            conversation = Conversation(
                id=row[0],
                mandate_id=row[1],
                user_id=row[2],
                messages=self._load_messages(cursor, row[0]),
                created_at=row[3],
                updated_at=row[4]
            )
            
            return conversation
            
        except connector.Error as mysql_error:
            logger.error(f"Error finding conversation: {str(mysql_error)}")
            raise repository.RepositoryError(
                f"Could not find conversation: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
    
    @override
    def find_by_mandate_id(self, mandate_id: str) -> List[Conversation]:
        """Find conversations by mandate ID"""
        cursor = None
        conversations = []
        
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """SELECT id, mandate_id, user_id, created_at, updated_at
                      FROM conversations
                      WHERE mandate_id = %s
                      ORDER BY updated_at DESC"""
            cursor.execute(query, (mandate_id,))

            all_rows = cursor.fetchall()

            if not all_rows:
                return []
            
            conversations = [Conversation(
                id,
                mandate_id,
                user_id,
                self._load_messages(cursor, id),
                created_at,
                updated_at
            ) for id, mandate_id, user_id, messages, created_at, updated_at in all_rows]
            
            return conversations
            
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                f"Could not find conversations: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
                
    @override       
    def find_by_mandate_and_user(self, mandate_id: str, user_id: str) -> List[Conversation]:
        """Find conversations by both mandate ID and user ID
        
        Args:
            mandate_id: ID of the mandate
            user_id: ID of the user who owns the conversations
            
        Returns:
            List of conversations owned by the user for the specified mandate
        """
        cursor = None
        conversations = []
        
        try:
            if not self.connection.is_connected():
                self.connection.connect()
                
            cursor = self.connection.cursor()
            
            query = """SELECT id, mandate_id, user_id, created_at, updated_at
                      FROM conversations
                      WHERE mandate_id = %s AND user_id = %s
                      ORDER BY updated_at DESC"""
            cursor.execute(query, (mandate_id, user_id))

            all_rows = cursor.fetchall()

            if not all_rows:
                return []
            
            conversations = [
                Conversation(
                    id=id,
                    mandate_id=mandate_id,
                    user_id=user_id,
                    messages=self._load_messages(cursor, id),
                    created_at=created_at,
                    updated_at=updated_at
                )
                for id, mandate_id, user_id, created_at, updated_at in all_rows
            ]
            return conversations
            
        except connector.Error as mysql_error:
            raise repository.RepositoryError(
                f"Could not find conversations: {str(mysql_error)}"
            ) from mysql_error
        finally:
            if cursor:
                cursor.close()
            
            return conversations

    def _get_message_ids(self, cursor, conversation_id: str) -> set:
        """Get set of existing message IDs for a conversation"""
        query = "SELECT id FROM conversation_messages WHERE conversation_id = %s"
        cursor.execute(query, (conversation_id,))
        
        return {row[0] for row in cursor.fetchall()}
    
    def _add_messages(self, cursor, messages: List[Message], conversation_id: str) -> None:
        """Insert multiple messages for a conversation"""
        query = """INSERT INTO conversation_messages
                  (id, conversation_id, role, content, created_at)
                  VALUES (%s, %s, %s, %s, %s)"""
        
        message_values = [
            (msg.id, conversation_id, msg.role, msg.content, msg.created_at)
            for msg in messages
        ]
        
        cursor.executemany(query, message_values)
    
    def _load_messages(self, cursor, conversation_id: str) -> List[Message]:
        """Helper method to load conversation messages
        
        Args:
            cursor: Database cursor
            conversation_id: ID of the conversation to load messages for
            
        Returns:
            List of Message domain entities for this conversation
        """
        query = """SELECT id, role, content, created_at 
                  FROM conversation_messages 
                  WHERE conversation_id = %s
                  ORDER BY created_at ASC"""
        cursor.execute(query, (conversation_id,))
        
        all_rows = cursor.fetchall()    
        
        messages = [Message(
            id=id,
            conversation_id=conversation_id,
            role=role,
            content=content,
            created_at=created_at
        ) for id, role, content, created_at in all_rows]
            
        return messages
