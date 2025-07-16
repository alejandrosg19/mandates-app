"""Client for interacting with Language Model APIs"""

from melitk.genai import ChatCompletion
from melitk.genai.models import OPENAI
from melitk import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class GenAIClient:
    """Client for interacting with Language Model APIs"""
    
    def __init__(self, llm_config: Dict[str, Any]):
        """Initialize with configuration parameters
        
        Args:
            llm_config: Configuration dictionary containing model settings
        """
        self._llm_config = llm_config
        
    def initialize_client(self):
        """Create a configured ChatCompletion client
        
        Returns:
            Initialized ChatCompletion client
        """
        model_name = self._llm_config.get("model", "GPT_4O").replace("-", "_").upper()
        model = getattr(OPENAI, model_name, OPENAI.GPT_4O)
        
        return ChatCompletion(
            model=model,
            model_params={
                "temperature": self._llm_config.get("temperature", 0.7),
                "top_p": self._llm_config.get("top_p", 1),
                "max_tokens": self._llm_config.get("max_tokens", 4000)
            }
        )
    
    def generate_response(self, messages: List[Dict[str, str]]) -> Dict:
        """Send messages to the LLM and return raw response
        
        Args:
            messages: List of message objects with role and content keys
            
        Returns:
            Raw response from the LLM API
            
        Raises:
            Exception: If the API call fails
        """
        chat_completion = self.initialize_client()
        return chat_completion.generate(messages)
