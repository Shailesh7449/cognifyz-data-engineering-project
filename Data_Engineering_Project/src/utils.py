"""
Utility functions for Railway Data Engineering Project
Provides logging, exception handling and helper utilities
"""

import logging
import pandas as pd
from typing import Optional
from pathlib import Path

from .config import LOG_FORMAT


def setup_logger(name: str = "railway_project", level: int = logging.INFO) -> logging.Logger:
    """Setup professional logger with consistent formatting"""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(LOG_FORMAT)
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger


def validate_file_exists(file_path: Path) -> bool:
    """Validate if file exists with proper exception handling"""
    try:
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        return True
    except Exception as e:
        logging.error(f"File validation failed: {e}")
        return False


def safe_strip_string(value) -> str:
    """Safely strip whitespace from string values"""
    try:
        if pd.isna(value):
            return value
        if isinstance(value, str):
            return value.strip()
        return value
    except Exception:
        return value


def standardize_station_name(name: str) -> str:
    """
    Standardize station names - uppercase, strip, remove extra spaces
    Production quality implementation for data consistency
    """
    try:
        if pd.isna(name):
            return name
        # Strip leading/trailing whitespace
        name = str(name).strip()
        # Remove extra internal spaces
        name = " ".join(name.split())
        # Convert to uppercase
        name = name.upper()
        return name
    except Exception as e:
        logging.warning(f"Failed to standardize station name '{name}': {e}")
        return name


logger = setup_logger()
