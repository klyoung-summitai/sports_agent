"""
Infrastructure: Local LLM Provider
Concrete implementation using local LLM (e.g., Ollama, LlamaCpp).
"""
from typing import List, Optional

import aiohttp

from ...application.interfaces import ILLMProvider, LLMMessage, LLMResponse


class LocalLLMProvider(ILLMProvider):
    """
    Local LLM implementation using Ollama or similar.
    Provides privacy and cost benefits for on-premise deployment.
    """
    
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "llama2",
    ):
        """Initialize local LLM provider."""
        self._base_url = base_url
        self._model = model
    
    async def generate_response(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Generate a response from the local language model."""
        try:
            # Build prompt from messages
            prompt = self._build_prompt(messages)
            
            # Call local LLM API (Ollama format)
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self._model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                    },
                }
                
                if max_tokens:
                    payload["options"]["num_predict"] = max_tokens
                
                async with session.post(
                    f"{self._base_url}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60),
                ) as response:
                    if response.status != 200:
                        raise Exception(f"LLM API error: {response.status}")
                    
                    data = await response.json()
                    content = data.get("response", "")
                    
                    # Estimate token usage
                    token_usage = self.count_tokens(prompt) + self.count_tokens(content)
                    
                    return LLMResponse(
                        content=content,
                        token_usage=token_usage,
                        model=self._model,
                        finish_reason="stop",
                    )
        
        except Exception as e:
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
            prompt = f"""Summarize the following conversation in {max_length} words or less. 
Focus on key topics, entities, and outcomes.

Conversation:
{text}

Summary:"""
            
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self._model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": max_length * 2,
                    },
                }
                
                async with session.post(
                    f"{self._base_url}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60),
                ) as response:
                    if response.status != 200:
                        raise Exception(f"LLM API error: {response.status}")
                    
                    data = await response.json()
                    return data.get("response", "")
        
        except Exception as e:
            return f"Error generating summary: {str(e)}"
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in the given text (rough approximation)."""
        # Rough estimate: ~4 characters per token
        return len(text) // 4
    
    def get_model_name(self) -> str:
        """Get the name of the model being used."""
        return self._model
    
    def _build_prompt(self, messages: List[LLMMessage]) -> str:
        """Build a prompt string from messages."""
        prompt_parts = []
        
        for msg in messages:
            if msg.role == "system":
                prompt_parts.append(f"System: {msg.content}\n")
            elif msg.role == "user":
                prompt_parts.append(f"User: {msg.content}\n")
            elif msg.role == "assistant":
                prompt_parts.append(f"Assistant: {msg.content}\n")
        
        prompt_parts.append("Assistant:")
        return "\n".join(prompt_parts)
