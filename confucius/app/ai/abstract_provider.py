from abc import ABC, abstractmethod
from typing import Dict, List, Optional

class AbstractAIProvider(ABC):
    """
    Abstract base class for AI providers.
    All AI integrations must implement this interface.
    """

    def __init__(self, api_key: str, base_url: str = None, model: str = None):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    @abstractmethod
    def function_call(self, messages: List[Dict], tools: List[Dict],
                     system_prompt: str = None) -> Dict:
        """
        Execute function calling with provided tools.

        Args:
            messages: Conversation history
            tools: Function calling schemas
            system_prompt: Optional system prompt

        Returns:
            Dict with format:
            {
                "function_name": str,
                "arguments": Dict,
                "message": str
            }
            Returns None if no function called.
        """
        pass

