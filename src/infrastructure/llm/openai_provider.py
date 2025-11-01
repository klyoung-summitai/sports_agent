"""
Infrastructure: OpenAI LLM Provider
Concrete implementation using OpenAI's API.
"""
from typing import List, Optional

from openai import AsyncOpenAI

from ...application.interfaces import ILLMProvider, LLMMessage, LLMResponse


class OpenAIProvider(ILLMProvider):
    """
    OpenAI implementation of LLM provider.
    Supports GPT models for chat and summarization.
    """
    
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4",
        organization: Optional[str] = None,
    ):
        """Initialize OpenAI provider with API credentials."""
        self._model = model
        
        # Create async OpenAI client (v1.0+ API)
        self._client = AsyncOpenAI(
            api_key=api_key,
            organization=organization,
        )
    
    async def generate_response(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Generate a response from the language model."""
        try:
            # Convert messages to OpenAI format
            openai_messages = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ]
            
            # Call OpenAI API (v1.0+ syntax)
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=openai_messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            # Extract response data
            choice = response.choices[0]
            content = choice.message.content
            token_usage = response.usage.total_tokens if response.usage else 0
            finish_reason = choice.finish_reason
            
            return LLMResponse(
                content=content,
                token_usage=token_usage,
                model=self._model,
                finish_reason=finish_reason,
            )
        
        except Exception as e:
            # Return error response
            return LLMResponse(
                content=f"Error generating response: {str(e)}",
                token_usage=0,
                model=self._model,
                finish_reason="error",
            )
    
    async def generate_summary(
        self,
        text: str,
        max_length: int = 200,
    ) -> str:
        """Generate a summary of the given text."""
        try:
            messages = [
                {
                    "role": "system",
                    "content": f"Summarize the following conversation in {max_length} words or less. Focus on key topics, entities, and outcomes.",
                },
                {
                    "role": "user",
                    "content": text,
                },
            ]
            
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=0.3,
                max_tokens=max_length * 2,  # Rough token estimate
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            return f"Error generating summary: {str(e)}"
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in the given text (rough approximation)."""
        # Rough estimate: ~4 characters per token for English
        # In production, use tiktoken library for accurate counting
        return len(text) // 4
    
    def get_model_name(self) -> str:
        """Get the name of the model being used."""
        return self._model
