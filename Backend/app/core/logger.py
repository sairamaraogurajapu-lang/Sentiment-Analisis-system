# app/core/logger.py

import logging
import sys

def setup_logging():
    """Setup logging configuration"""
    logger = logging.getLogger("sentiment_analysis")
    logger.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()