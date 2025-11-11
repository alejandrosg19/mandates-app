# type: ignore[attr-defined]
# pylint: disable=C0103, W0622, E1136
"""Service for managing mandate conversations"""

from typing import List, Optional, Dict, Any
import datetime as dt
from uuid import uuid4
from app.domain.conversation import Conversation, Message
from app.storage.conversation import AbstractConversationRepository
from app.storage.mandate import AbstractMandateRepository
from app.infra.genai import GenAIClient
from app.storage import repository
from melitk import logging

logger = logging.getLogger(__name__)
class Service:
    """Service for managing mandate conversations following Domain-Driven Design"""
    
    _CONVERSATION_PROMPT = (
        "You are an AI assistant specialized in answering questions about a specific mandate document.\n"
        "The mandate document is provided in the context.\n"
        "Answer questions based only on information in the document.\n"
        "If information is not in the document, kindly state that you don't have that information.\n"
    )
    
    def __init__(
        self,
        conversation_repository: AbstractConversationRepository,
        mandate_repository: AbstractMandateRepository,
        genai_client: GenAIClient,
    ):
        """Initialize conversation service
        
        Args:
            conversation_repository: Repository for storing conversations
            mandate_repository: Repository for accessing mandate information
            genai_client: Client for interacting with GenAI
        """
        self.conversation_repository = conversation_repository
        self.mandate_repository = mandate_repository
        self.genai_client = genai_client
    
    def create_conversation(self, mandate_id: str, user_id: str) -> str:
        """Create a new conversation for a mandate
        
        Args:
            mandate_id: ID of the mandate
            user_id: ID of the user who owns the conversation
            
        Returns:
            ID of the created conversation
            
        Raises:
            ValueError: If mandate not found
        """

        try:
            mandate = self.mandate_repository.find_by_id(mandate_id)
        except repository.NotFoundError:
            logger.error("Mandate not found")
            raise ValueError("Mandate not found")
        
        conversation = Conversation(
            id=uuid4().hex,
            mandate_id=mandate.id,
            user_id=user_id,
            messages=[],
            created_at=dt.datetime.now(dt.timezone.utc),
            updated_at=dt.datetime.now(dt.timezone.utc)
        )
        
        return self.conversation_repository.add(conversation)
    
    def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Get a conversation by ID
        
        Args:
            conversation_id: ID of the conversation to retrieve
            
        Returns:
            Dictionary representation of the conversation or None if not found
        """
        conversation = self.conversation_repository.find_by_id(conversation_id)
        if conversation is None:
            return None
        return conversation.to_dict()
        
    def get_last_conversation(self, mandate_id: str, user_id: str) -> Optional[Conversation]:
        """Get the latest conversation for a specific mandate and user
        
        Args:
            mandate_id: ID of the mandate
            user_id: ID of the user who owns the conversation
            
        Returns:
            Conversation or None if not found
        """
        conversations = self.conversation_repository.find_by_mandate_and_user(
            mandate_id, user_id
        )

        if not conversations:
            logger.error("No conversations found for mandate %s and user %s", mandate_id, user_id)
            return None
        
        return conversations[0].to_dict()

    def get_conversations(self, mandate_id: str, user_id: str) -> List[Conversation]:
        """Get paginated conversations for a specific mandate and user
        
        Args:
            mandate_id: ID of the mandate
            user_id: ID of the user who owns the conversations
            
        Returns:
            List of conversations
        """
        return self.conversation_repository.find_by_mandate_and_user(
            mandate_id, user_id
        )

    def get_messages_for_llm(self, conversation: Conversation, mandate_content: str, include_context=True, max_messages=10) -> List[Dict[str, str]]:
        """Prepare messages for conversation with LLM
        
        Args:
            conversation: The conversation entity
            mandate_content: Content of the mandate document from the Mandate entity
            include_context: Whether to include document context in system message
            max_messages: Maximum number of recent messages to include (for context window management)
            
        Returns:
            List of message dictionaries formatted for LLM API consumption
        """
        messages = []
        
        if include_context:
            messages.append({
                "role": "system", 
                "content": f"You are answering questions about a mandate document. The document content is as follows:\n\n{mandate_content}"
            })
        
        # If we have many messages, take only the most recent ones
        # but always include at least the first user message for context
        if len(conversation.messages) > max_messages:
            messages.append({
                "role": conversation.messages[0].role,
                "content": conversation.messages[0].content
            })
            
            messages.append({
                "role": "system",
                "content": f"[Note: {len(conversation.messages) - max_messages} earlier messages were truncated to fit context window]"
            })
            
            for msg in conversation.messages[-max_messages+1:]:
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })
        else:
            for msg in conversation.messages:
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })
        
        return messages
        
    def add_message(self, conversation: Conversation, role: str, content: str) -> Message:
        """Add a new message to the conversation
        
        Args:
            conversation: The conversation to add the message to
            role: The role of the message sender (user or assistant)
            content: The content of the message
            
        Returns:
            The created message
        """
        message = Message(
            id=uuid4().hex,
            conversation_id=conversation.id,
            role=role,
            content=content,
            created_at=dt.datetime.now(dt.timezone.utc)
        )
        conversation.messages.append(message)
        conversation.updated_at = dt.datetime.now(dt.timezone.utc)
        return message

    def send_message(self, conversation_id: str, user_question: str) -> Message:
        """Send a user message and get AI response
        
        Args:
            conversation_id: ID of the conversation
            user_question: User's question
            
        Returns:
            Message: The AI's response
            
        Raises:
            ValueError: If conversation or mandate not found
        """
        conversation = self.conversation_repository.find_by_id(conversation_id)
        mandate = self.mandate_repository.find_by_id(conversation.mandate_id)

        self.add_message(conversation, "user", user_question)
        
        messages = self.get_messages_for_llm(
            conversation=conversation,
            mandate_content=mandate.file_content,  
            include_context=True, 
            max_messages=15
        )

        try:
            response = self.genai_client.generate_response(messages)
            ai_response = response["content"][0]["text"]
            
            message = self.add_message(conversation, "assistant", ai_response)
            
            self.conversation_repository.update(conversation)
            
            return message.to_dict()
            
        except Exception as e:
            logger.error(f"Error generating AI response: {str(e)}")
            raise ValueError(f"Failed to generate response: {str(e)}")
