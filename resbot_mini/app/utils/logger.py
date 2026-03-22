"""
LOGGER UTILITY - Structured Logging
====================================

OOP Concept: UTILITY FUNCTIONS
- Not a "core" class, but provides reusable functionality
- Follows DRY principle (Don't Repeat Yourself)

Usage:
    from app.utils.logger import get_logger
    
    log = get_logger("MyModule")
    log.info("Something happened")
    log.error("Something went wrong")
"""

import logging
import os


def get_logger(name: str) -> logging.Logger:
    """
    Create and configure a logger.
    
    Args:
        name (str): Logger name (usually __name__ or module name)
        
    Returns:
        logging.Logger: Configured logger instance
        
    Example:
        log = get_logger("app.clients.hf_local")
        log.info("Model loaded")
    """
    
    # Read log level from environment (default: INFO)
    log_level = os.getenv("RESBOT_LOG_LEVEL", "INFO").upper()
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level))
    
    # Add console handler if not already present
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger
