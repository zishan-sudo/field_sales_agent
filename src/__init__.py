"""
Voice-First Field Sales Agent

AI-powered voice assistant for field sales representatives.
Provides visit planning, meeting preparation, and call summarization capabilities.
"""

__version__ = "1.0.0"
__author__ = "Field Sales Agent Team"

from .utils.config import get_settings
from .utils.logger import get_logger

__all__ = ["get_settings", "get_logger"]
