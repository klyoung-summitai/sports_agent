"""
Application Interfaces: LLM Provider Interface
Defines contract for language model interactions.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class LLMMessage:
    """Message format for LLM interactions."""
    role: str  # "system", "user", "assistant"
    content: str


@dataclass
class LLMResponse:
    """Response from LLM."""
    content: str
    token_usage: int
    model: str
    finish_reason: str


class ILLMProvider(ABC):
    """Interface for language model providers."""
    
    @abstractmethod
    async def generate_response(
        self,
        messages: List[LLMMessage],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """Generate a response from the language model."""
        pass
    
    @abstractmethod
    async def generate_summary(
        self,
        text: str,
        max_length: int = 200,
    ) -> str:
        """Generate a summary of the given text."""
        pass
    
    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Count tokens in the given text."""
        pass
    
    @abstractmethod
    def get_model_name(self) -> str:
        """Get the name of the model being used."""
        pass
