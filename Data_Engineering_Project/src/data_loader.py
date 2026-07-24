"""
Data Loader Module - Task 1.1
Handles loading of railway dataset with robust exception handling
"""

import pandas as pd
from pathlib import Path
from typing import Tuple, Optional
import logging

from .config import RAW_DATA_PATH, EXPECTED_COLUMNS
from .utils import setup_logger, validate_file_exists

logger = setup_logger(__name__)


class RailwayDataLoader:
    """Professional data loader for railway dataset"""
    
    def __init__(self, file_path: Path = RAW_DATA_PATH):
        self.file_path = Path(file_path)
        self.logger = setup_logger(self.__class__.__name__)
        
    def load_data(self) -> Optional[pd.DataFrame]:
        """
        Load railway dataset with comprehensive error handling
        
        Returns:
            pd.DataFrame: Loaded dataframe or None if failed
        """
        try:
            self.logger.info(f"Attempting to load data from: {self.file_path}")
            
            # Validate file exists
            if not validate_file_exists(self.file_path):
                self.logger.error(f"Dataset not found at {self.file_path}")
                return None
            
            # Load CSV with handling for quoted fields
            df = pd.read_csv(
                self.file_path,
                encoding='utf-8',
                dtype={'Train_No': str},  # Preserve leading zeros if any
                on_bad_lines='skip'  # Skip corrupted lines
            )
            
            # Convert Train_No to int where possible
            try:
                df['Train_No'] = pd.to_numeric(df['Train_No'], errors='coerce').astype('Int64')
            except Exception:
                pass
            
            self.logger.info(f"Successfully loaded {len(df)} rows and {len(df.columns)} columns")
            return df
            
        except pd.errors.EmptyDataError:
            self.logger.error("Dataset is empty")
            return None
        except pd.errors.ParserError as e:
            self.logger.error(f"CSV parsing error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error while loading data: {e}", exc_info=True)
            return None
    
    def validate_schema(self, df: pd.DataFrame) -> Tuple[bool, str]:
        """
        Validate dataframe schema against expected columns
        
        Returns:
            Tuple[bool, str]: (is_valid, message)
        """
        try:
            if df is None or df.empty:
                return False, "DataFrame is None or empty"
            
            # Check expected columns
            missing_cols = set(EXPECTED_COLUMNS) - set(df.columns)
            if missing_cols:
                return False, f"Missing columns: {missing_cols}"
            
            # Check for at least some data
            if len(df) == 0:
                return False, "No data rows found"
            
            return True, "Schema validation passed"
            
        except Exception as e:
            self.logger.error(f"Schema validation error: {e}")
            return False, str(e)


def load_railway_data(file_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """
    Convenience function to load railway data
    Used for simple imports in notebooks and main.py
    """
    loader = RailwayDataLoader(file_path)
    df = loader.load_data()
    
    if df is None:
        raise RuntimeError(f"Failed to load data from {file_path}")
    
    is_valid, message = loader.validate_schema(df)
    if not is_valid:
        loader.logger.warning(f"Schema validation warning: {message}")
    
    loader.logger.info(f"Data loaded: {df.shape[0]} rows, {df.shape[1]} columns")
    return df


if __name__ == "__main__":
    # Quick test
    df = load_railway_data()
    print(df.head(10))
