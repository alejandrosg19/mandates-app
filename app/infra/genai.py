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
        
    def initialize_client(self, ctx: dict = None):
        """Create a configured ChatCompletion client
        
        Args:
            ctx: Context dictionary containing traceability headers.
                 If None, framework handles traceability automatically (non-threaded scenarios).
        
        Returns:
            Initialized ChatCompletion client
        """
        model_config = self._llm_config.get("model", "gpt-4o")
        read_timeout = self._llm_config.get("read_timeout")
        if model_config.isupper() and '_' in model_config:
            model = model_config.lower().replace('_', '-')
        else:
            model = model_config.lower()
        
        logger.info(f"Using model: {model}")
        logger.info(f"Using read_timeout: {read_timeout}ms")
        config = {
            "READ_TIMEOUT": read_timeout,
        } 

        chat_completion_params = {
            "model": model,
            "model_params": {
                "temperature": self._llm_config.get("temperature", 0.7),
                "top_p": self._llm_config.get("top_p", 1),
                "max_tokens": self._llm_config.get("max_tokens", 4000)
            },
            "restclient_config": config
        }

        if ctx:
            chat_completion_params["extra_headers"] = ctx
            logger.debug("Using provided traceability headers for threading scenario" , extra={"tags": {"ctx": ctx}})
        else:
            logger.debug("No context provided, framework will handle traceability automatically", extra={"tags": {"ctx": ctx}})
        
        response = ChatCompletion(**chat_completion_params)
        return response

    def generate_response(self, messages: List[Dict[str, str]], ctx: dict = None) -> Dict:
        """Send messages to the LLM and return raw response
        
        Args:
            messages: List of message objects with role and content keys
            
        Returns:
            Raw response from the LLM API
            
        Raises:
            Exception: If the API call fails
        """
        chat_completion = self.initialize_client(ctx)
        return chat_completion.generate(messages)
