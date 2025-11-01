"""
Infrastructure: Structured Logger
Provides structured logging with context and PII redaction.
"""
import logging
import re
from typing import Any, Dict, Optional


class StructuredLogger:
    """
    Structured logger with PII redaction and context management.
    Ensures sensitive data is not logged.
    """
    
    # Patterns for PII detection
    EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    PHONE_PATTERN = re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b')
    SSN_PATTERN = re.compile(r'\b\d{3}-\d{2}-\d{4}\b')
    
    def __init__(self, name: str, log_level: str = "INFO"):
        """Initialize structured logger."""
        self._logger = logging.getLogger(name)
        self._logger.setLevel(getattr(logging, log_level.upper()))
        self._context: Dict[str, Any] = {}
    
    def set_context(self, **kwargs) -> None:
        """Set logging context (e.g., user_id, session_id)."""
        self._context.update(kwargs)
    
    def clear_context(self) -> None:
        """Clear logging context."""
        self._context.clear()
    
    def _redact_pii(self, message: str) -> str:
        """Redact PII from log messages."""
        # Redact emails
        message = self.EMAIL_PATTERN.sub("[EMAIL_REDACTED]", message)
        
        # Redact phone numbers
        message = self.PHONE_PATTERN.sub("[PHONE_REDACTED]", message)
        
        # Redact SSN
        message = self.SSN_PATTERN.sub("[SSN_REDACTED]", message)
        
        return message
    
    def _format_message(self, message: str, extra: Optional[Dict] = None) -> str:
        """Format message with context."""
        parts = [message]
        
        if self._context:
            context_str = " | ".join(f"{k}={v}" for k, v in self._context.items())
            parts.append(f"[Context: {context_str}]")
        
        if extra:
            extra_str = " | ".join(f"{k}={v}" for k, v in extra.items())
            parts.append(f"[Extra: {extra_str}]")
        
        return " ".join(parts)
    
    def info(self, message: str, **kwargs) -> None:
        """Log info message."""
        formatted = self._format_message(message, kwargs)
        redacted = self._redact_pii(formatted)
        self._logger.info(redacted)
    
    def warning(self, message: str, **kwargs) -> None:
        """Log warning message."""
        formatted = self._format_message(message, kwargs)
        redacted = self._redact_pii(formatted)
        self._logger.warning(redacted)
    
    def error(self, message: str, exc_info: bool = False, **kwargs) -> None:
        """Log error message."""
        formatted = self._format_message(message, kwargs)
        redacted = self._redact_pii(formatted)
        self._logger.error(redacted, exc_info=exc_info)
    
    def debug(self, message: str, **kwargs) -> None:
        """Log debug message."""
        formatted = self._format_message(message, kwargs)
        redacted = self._redact_pii(formatted)
        self._logger.debug(redacted)
