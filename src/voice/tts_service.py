"""TTS (Text-to-Speech) service abstraction."""

from abc import ABC, abstractmethod
from typing import Optional

from livekit.plugins import openai

from ..utils.config import get_settings
from ..utils.logger import get_logger

logger = get_logger(__name__)


class TTSService(ABC):
    """Abstract base class for TTS services."""
    
    @abstractmethod
    async def synthesize(self, text: str) -> bytes:
        """Convert text to speech audio."""
        pass


class OpenAITTSService(TTSService):
    """OpenAI TTS service."""
    
    def __init__(self):
        self.settings = get_settings()
        self._client = None
    
    def get_client(self):
        """Get or create the OpenAI TTS client."""
        if self._client is None:
            self._client = openai.TTS(voice=self.settings.voice_model)
        return self._client
    
    async def synthesize(self, text: str) -> bytes:
        """Convert text to speech using OpenAI TTS."""
        try:
            client = self.get_client()
            # Note: This is a simplified implementation
            # In practice, you'd handle the audio format properly
            return await client.tts(text)
        except Exception as e:
            logger.error(f"TTS synthesis error: {e}")
            return b""


class TTSServiceFactory:
    """Factory for creating TTS services."""
    
    @staticmethod
    def create(service_type: str = "openai") -> TTSService:
        """Create a TTS service instance."""
        if service_type.lower() == "openai":
            return OpenAITTSService()
        else:
            raise ValueError(f"Unsupported TTS service: {service_type}")
