"""Logging configuration for the field sales agent."""

import logging
import sys
from functools import lru_cache
from pathlib import Path
from typing import Optional

from .config import get_settings


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    format_string: Optional[str] = None,
) -> None:
    """Configure logging for the application."""
    
    if format_string is None:
        format_string = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=format_string,
        handlers=[],
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(format_string))
    logging.getLogger().addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_path)
        file_handler.setFormatter(logging.Formatter(format_string))
        logging.getLogger().addHandler(file_handler)


@lru_cache()
def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the specified name."""
    settings = get_settings()
    
    # Setup logging if not already configured
    if not logging.getLogger().handlers:
        log_file = "logs/field_sales_agent.log" if not settings.is_development else None
        setup_logging(
            level=settings.log_level,
            log_file=log_file,
        )
    
    return logging.getLogger(name)
