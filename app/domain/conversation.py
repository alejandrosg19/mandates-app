"""Domain entities for mandate conversations"""

from dataclasses import dataclass
from datetime import datetime
import typing

@dataclass
class Message:
    """Represents a single message in a conversation"""
    id: str
    conversation_id: str
    role: str
    content: str
    created_at: typing.Optional[datetime]
    
    @staticmethod
    def from_dict(obj: dict) -> 'Message':
        """Converts a dictionary to a Message object"""
        _id = str(obj.get("id"))
        _conversation_id = str(obj.get("conversation_id"))
        _role = str(obj.get("role"))
        _content = str(obj.get("content"))
        _created_at: typing.Optional[datetime] = (
            datetime.fromisoformat(obj["created_at"])
            if isinstance(obj.get("created_at"), str)
            else None
        )
        return Message(
            id=_id,
            conversation_id=_conversation_id,
            role=_role,
            content=_content,
            created_at=_created_at
        )
    
    def to_dict(self) -> dict[str, typing.Any]:
        """Converts a Message object to a dictionary"""
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "role": self.role,
            "content": self.content,
            "created_at": self.created_at
        }

@dataclass
class Conversation:
    """Domain entity representing a conversation about a mandate"""
    id: str
    mandate_id: str
    user_id: str
    messages: typing.List[Message]
    created_at: typing.Optional[datetime]
    updated_at: typing.Optional[datetime]
    
    @staticmethod
    def from_dict(obj: dict) -> "Conversation":
        """Converts a dictionary to a Conversation object"""
        _id = str(obj.get("id"))
        _mandate_id = str(obj.get("mandate_id"))
        _user_id = str(obj.get("user_id"))
        _messages = []
        if obj.get("messages"):
            _messages = [Message.from_dict(msg) for msg in obj.get("messages")]
        
        _created_at: typing.Optional[datetime] = (
            datetime.fromisoformat(obj["created_at"])
            if isinstance(obj.get("created_at"), str)
            else None
        )
        _updated_at: typing.Optional[datetime] = (
            datetime.fromisoformat(obj["updated_at"])
            if isinstance(obj.get("updated_at"), str)
            else None
        )
        
        return Conversation(
            id=_id,
            mandate_id=_mandate_id,
            user_id=_user_id,
            messages=_messages,
            created_at=_created_at,
            updated_at=_updated_at
        )
    
    def to_dict(self) -> dict[str, typing.Any]:
        """Converts a Conversation object to a dictionary"""
        return {
            "id": self.id,
            "mandate_id": self.mandate_id,
            "user_id": self.user_id,
            "messages": [msg.to_dict() for msg in self.messages],
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
        
