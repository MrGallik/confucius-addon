from typing import List, Dict, Optional
from openai import OpenAI
import json
from .abstract_provider import AbstractAIProvider

class OpenAIProvider(AbstractAIProvider):
    """OpenAI implementation of AI provider."""

    def __init__(self, api_key: str, base_url: str = None, model: str = None):
        super().__init__(api_key, base_url, model)
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url or "https://api.openai.com/v1"
        )
        self.model = model or "gpt-4o-mini"

    def function_call(self, messages: List[Dict], tools: List[Dict],
                     system_prompt: str = None) -> Optional[Dict]:
        """Execute function calling."""
        try:
            # Prepare messages
            full_messages = []
            if system_prompt:
                full_messages.append({"role": "system", "content": system_prompt})
            full_messages.extend(messages)

            # Call API with tools
            response = self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                tools=tools,
                tool_choice="auto"
            )

            message = response.choices[0].message

            # Check if function was called
            if message.tool_calls:
                tool_call = message.tool_calls[0]
                return {
                    "function_name": tool_call.function.name,
                    "arguments": json.loads(tool_call.function.arguments),
                    "message": message.content or ""
                }

            # No function called - return the AI's final message
            return {
                "message": message.content or "I couldn't complete that request."
            }

        except Exception as e:
            raise Exception(f"OpenAI function call error: {str(e)}")
