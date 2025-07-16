# type: ignore[misc]
# pylint: disable=C0103, W0622
"""This module defines the abstract class for the conversation repository"""

from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.conversation import Conversation

class AbstractConversationRepository(ABC):
    """Defines all operations that can be performed for conversations"""
    
    @abstractmethod
    def add(self, conversation: Conversation) -> int:
        """Add a new conversation to the repository"""
    
    @abstractmethod
    def update(self, conversation: Conversation) -> None:
        """Update an existing conversation in the repository"""
    
    @abstractmethod
    def find_by_id(self, conversation_id: str) -> Conversation:
        """Find a conversation by ID in the repository"""
        
    @abstractmethod
    def find_all(self) -> List[Conversation]:
        """Find all conversations in the repository"""

    @abstractmethod
    def find_by_mandate_id(self, mandate_id: str) -> List[Conversation]:
        """Find conversations by mandate ID in the repository"""
    
    @abstractmethod
    def find_by_mandate_and_user(self, mandate_id: str, user_id: str) -> List[Conversation]:
        """Find conversations by mandate ID and user ID in the repository"""
        
