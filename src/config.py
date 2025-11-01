"""
Application Configuration
Manages environment variables and settings.
"""
import os
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """
    
    # Application
    app_name: str = "Sports Stats Agent"
    debug: bool = False
    
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/sports_agent"
    )
    
    # Redis
    redis_url: str = os.getenv(
        "REDIS_URL",
        "redis://localhost:6379/0"
    )
    
    # LLM Provider
    llm_provider: str = os.getenv("LLM_PROVIDER", "local")  # "openai" or "local"
    llm_model: str = os.getenv("LLM_MODEL", "llama2")
    local_llm_url: str = os.getenv("LOCAL_LLM_URL", "http://localhost:11434")
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    max_context_tokens: int = int(os.getenv("MAX_CONTEXT_TOKENS", "8000"))
    
    # Security
    jwt_secret: str = os.getenv("JWT_SECRET", "change-me-in-production")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    
    # Observability
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    enable_metrics: bool = os.getenv("ENABLE_METRICS", "true").lower() == "true"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
