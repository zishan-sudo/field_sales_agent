"""ASR (Automatic Speech Recognition) service abstraction."""

from abc import ABC, abstractmethod
from typing import Optional

from livekit.plugins import openai

from ..utils.config import get_settings
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ASRService(ABC):
    """Abstract base class for ASR services."""
    
    @abstractmethod
    async def transcribe(self, audio_data: bytes) -> str:
        """Transcribe audio data to text."""
        pass


class OpenAIASRService(ASRService):
    """OpenAI Whisper-based ASR service."""
    
    def __init__(self):
        self.settings = get_settings()
        self._client = None
    
    def get_client(self):
        """Get or create the OpenAI STT client."""
        if self._client is None:
            self._client = openai.STT()
        return self._client
    
    async def transcribe(self, audio_data: bytes) -> str:
        """Transcribe audio data using OpenAI Whisper."""
        try:
            client = self.get_client()
            # Note: This is a simplified implementation
            # In practice, you'd handle the audio format properly
            return await client.stt(audio_data)
        except Exception as e:
            logger.error(f"ASR transcription error: {e}")
            return ""


class ASRServiceFactory:
    """Factory for creating ASR services."""
    
    @staticmethod
    def create(service_type: str = "openai") -> ASRService:
        """Create an ASR service instance."""
        if service_type.lower() == "openai":
            return OpenAIASRService()
        else:
            raise ValueError(f"Unsupported ASR service: {service_type}")
