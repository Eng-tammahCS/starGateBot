"""
Logging configuration with Windows Unicode support
"""
import logging
import sys
import os
from typing import Optional

def setup_logger(log_level: str = "INFO") -> logging.Logger:
    """
    Setup logger with Windows Unicode support and no emojis
    """
    # Configure UTF-8 encoding for Windows console
    if sys.platform == "win32":
        # Try to set UTF-8 encoding for Windows console
        try:
            sys.stdout.reconfigure(encoding='utf-8')
            sys.stderr.reconfigure(encoding='utf-8')
        except (AttributeError, OSError):
            # Fallback for older Python versions or restricted environments
            pass
    
    # Create formatter without emojis for Windows compatibility
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    
    # File handler with UTF-8 encoding
    file_handler = logging.FileHandler("app.log", encoding='utf-8')
    file_handler.setFormatter(formatter)
    
    # Configure logger
    logger = logging.getLogger("whatsapp_bot")
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    # Prevent duplicate logs
    logger.propagate = False
    
    return logger

# Initialize logger with default level (will be reconfigured in main.py)
logger = setup_logger()