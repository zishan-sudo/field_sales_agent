"""Configuration management for the field sales agent."""

import os
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # LLM API Keys
    openai_api_key: str = Field(..., description="OpenAI API key")
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic API key")
    
    # LiveKit Configuration
    livekit_url: str = Field(default="ws://localhost:7880", description="LiveKit server URL")
    livekit_api_key: str = Field(default="devkey", description="LiveKit API key")
    livekit_api_secret: str = Field(default="secret", description="LiveKit API secret")
    
    # Voice Services (optional)
    deepgram_api_key: Optional[str] = Field(None, description="Deepgram API key for ASR")
    elevenlabs_api_key: Optional[str] = Field(None, description="ElevenLabs API key for TTS")
    
    # Database
    crm_database_url: str = Field(default="sqlite:///./data/crm.db", description="CRM database URL")
    erp_database_url: str = Field(default="sqlite:///./data/erp.db", description="ERP database URL")
    
    # Vector Store
    chroma_persist_dir: str = Field(default="./data/chroma", description="ChromaDB persistence directory")
    
    # Application
    log_level: str = Field(default="INFO", description="Logging level")
    environment: str = Field(default="development", description="Environment (development/production)")
    
    # Model Configuration
    default_llm_model: str = Field(default="gpt-4o-mini", description="Default LLM model")
    text_to_sql_model: str = Field(default="gpt-4o", description="Model for text-to-SQL generation")
    temperature: float = Field(default=0.0, description="LLM temperature")
    max_tokens: int = Field(default=1000, description="Maximum tokens for LLM responses")
    
    # Voice Settings
    voice_model: str = Field(default="alloy", description="TTS voice model")
    sample_rate: int = Field(default=24000, description="Audio sample rate")
    
    # Performance Settings
    max_concurrent_requests: int = Field(default=10, description="Maximum concurrent API requests")
    request_timeout: int = Field(default=30, description="Request timeout in seconds")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment.lower() == "production"
    
    @property
    def has_voice_services(self) -> bool:
        """Check if voice service API keys are configured."""
        return bool(self.deepgram_api_key or self.elevenlabs_api_key)


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
