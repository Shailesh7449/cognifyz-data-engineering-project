"""
Data Cleaning Module - Task 1.3
Professional cleaning with missing value handling and standardization
Handles:
- Missing values (NaN, empty strings, whitespace)
- Station name standardization (uppercase, strip, double-space removal)
- Day column cleaning (fix 'Mondayd' -> 'Monday' etc)
- Train name standardization
"""

import pandas as pd
import numpy as np
import re
from typing import Tuple, Dict, Any
from pathlib import Path

from .config import CLEANED_DATA_PATH, DAYS_ORDER
from .utils import setup_logger, standardize_station_name, safe_strip_string

logger = setup_logger(__name__)


class RailwayDataCleaner:
    """Professional data cleaner for railway dataset"""
    
    def __init__(self, dataframe: pd.DataFrame):
        self.df_original = dataframe.copy()
        self.df = dataframe.copy()
        self.logger = setup_logger(self.__class__.__name__)
        self.cleaning_report = {
            'original_shape': self.df_original.shape,
            'missing_values_before': {},
            'missing_values_after': {},
            'standardization_changes': {},
            'day_cleaning_changes': {},
            'duplicate_removal': 0
        }
    
    def identify_missing_values(self) -> pd.DataFrame:
        """Comprehensive missing value identification"""
        try:
            report_data = []
            
            for col in self.df.columns:
                # Standard NaN count
                nan_count = self.df[col].isnull().sum()
                
                # Empty strings
                empty_count = 0
                whitespace_count = 0
                
                if self.df[col].dtype == 'object':
                    empty_count = (self.df[col].astype(str).str.strip() == '').sum()
                    # Whitespace only
                    whitespace_count = self.df[col].astype(str).apply(
                        lambda x: len(x) > 0 and x.strip() == '' if isinstance(x, str) else False
                    ).sum()
                
                report_data.append({
                    'Column': col,
                    'NaN_Count': nan_count,
                    'Empty_String_Count': empty_count,
                    'Whitespace_Only': whitespace_count,
                    'Total_Missing_Like': nan_count + empty_count,
                    'Missing_Percentage': round((nan_count + empty_count) / len(self.df) * 100, 2)
                })
            
            report_df = pd.DataFrame(report_data)
            self.cleaning_report['missing_values_before'] = report_df.to_dict('records')
            return report_df
            
        except Exception as e:
            self.logger.error(f"Error identifying missing values: {e}")
            return pd.DataFrame()
    
    def handle_missing_values(self, strategy: str = 'drop_or_fill') -> pd.DataFrame:
        """
        Handle missing values with multiple strategies
        
        Args:
            strategy: 'drop', 'fill', 'drop_or_fill'
        """
        try:
            self.logger.info(f"Handling missing values with strategy: {strategy}")
            initial_rows = len(self.df)
            
            # First, convert empty strings and whitespace to NaN for uniform handling
            for col in self.df.select_dtypes(include=['object']).columns:
                self.df[col] = self.df[col].replace(r'^\s*$', np.nan, regex=True)
            
            missing_before = self.df.isnull().sum().sum()
            
            if strategy == 'drop':
                self.df = self.df.dropna()
            elif strategy == 'fill':
                # Fill with appropriate defaults
                for col in self.df.columns:
                    if self.df[col].isnull().sum() > 0:
                        if col in ['Source_Station_Name', 'Destination_Station_Name', 'days', 'Train_Name']:
                            # Fill categorical with mode or UNKNOWN
                            mode_val = self.df[col].mode()
                            fill_val = mode_val.iloc[0] if not mode_val.empty else 'UNKNOWN'
                            self.df[col] = self.df[col].fillna(fill_val)
                        elif col == 'Train_No':
                            # Drop rows with missing Train_No - critical field
                            self.df = self.df.dropna(subset=[col])
            else:  # drop_or_fill
                # For this dataset, since Train_No is critical, drop if Train_No missing
                # For other columns, fill with UNKNOWN if any missing
                critical_cols = ['Train_No']
                self.df = self.df.dropna(subset=critical_cols)
                
                for col in ['Source_Station_Name', 'Destination_Station_Name', 'days', 'Train_Name']:
                    if col in self.df.columns and self.df[col].isnull().sum() > 0:
                        self.df[col] = self.df[col].fillna('UNKNOWN')
            
            missing_after = self.df.isnull().sum().sum()
            rows_removed = initial_rows - len(self.df)
            
            self.logger.info(f"Missing handling: {missing_before} -> {missing_after} NaNs, {rows_removed} rows removed")
            self.cleaning_report['missing_values_after'] = {
                'missing_before': int(missing_before),
                'missing_after': int(missing_after),
                'rows_removed': int(rows_removed)
            }
            
            return self.df
            
        except Exception as e:
            self.logger.error(f"Error handling missing values: {e}", exc_info=True)
            return self.df
    
    def clean_day_column(self) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Clean days column - fix 'Mondayd' -> 'Monday' etc
        This is the critical dirty data found in Task 1.1
        """
        try:
            self.logger.info("Cleaning 'days' column - fixing malformed values")
            
            original_unique = self.df['days'].unique().tolist()
            value_counts_before = self.df['days'].value_counts().to_dict()
            
            # Track changes
            changes = {}
            
            # Fix 1: Remove trailing 'd' from malformed days like 'Mondayd'
            # Pattern: days that end with 'd' but have an extra 'd' after full day name
            # Valid days: Monday, Tuesday, etc.
            # Malformed: Mondayd, Tuesdayd, etc.
            
            def fix_day_value(day):
                if pd.isna(day):
                    return day
                day_str = str(day).strip()
                
                # Check for exact valid days
                if day_str in DAYS_ORDER:
                    return day_str
                
                # Fix malformed: e.g., 'Mondayd' -> 'Monday'
                # Remove trailing 'd' if the string without last char is valid day
                if day_str.endswith('d') and len(day_str) > 1:
                    candidate = day_str[:-1]  # Remove last 'd'
                    if candidate in DAYS_ORDER:
                        return candidate
                
                # Additional cleanup: Title case
                # For any remaining, try to match case-insensitive
                day_lower = day_str.lower()
                for valid_day in DAYS_ORDER:
                    if day_lower == valid_day.lower() or day_lower == (valid_day.lower() + 'd'):
                        return valid_day
                    if day_lower.rstrip('d') == valid_day.lower():
                        return valid_day
                
                return day_str  # Return as is if no fix found
            
            self.df['days'] = self.df['days'].apply(fix_day_value)
            
            # Further standardization: Strip and Title Case (Monday, not MONDAY)
            self.df['days'] = self.df['days'].str.strip().str.title()
            
            # Validate against ordered days
            valid_days = set(DAYS_ORDER)
            invalid_days = set(self.df['days'].unique()) - valid_days
            
            if invalid_days:
                self.logger.warning(f"Still have invalid days after cleaning: {invalid_days}")
            
            new_unique = self.df['days'].unique().tolist()
            value_counts_after = self.df['days'].value_counts().to_dict()
            
            changes = {
                'unique_before': original_unique,
                'unique_after': new_unique,
                'invalid_after': list(invalid_days),
                'value_counts_before': value_counts_before,
                'value_counts_after': value_counts_after,
                'rows_affected': sum(1 for before, after in zip(
                    self.df_original['days'], self.df['days']
                ) if before != after) if len(self.df_original) == len(self.df) else 'N/A'
            }
            
            self.cleaning_report['day_cleaning_changes'] = changes
            self.logger.info(f"Day cleaning: {len(original_unique)} unique -> {len(new_unique)} unique")
            self.logger.info(f"Value counts after: {value_counts_after}")
            
            return self.df, changes
            
        except Exception as e:
            self.logger.error(f"Error cleaning day column: {e}", exc_info=True)
            return self.df, {}
    
    def standardize_station_names(self) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Standardize station names:
        - Uppercase
        - Strip leading/trailing whitespace
        - Remove extra internal spaces (double spaces -> single)
        - Remove leading/trailing punctuation inconsistencies? Keep as is but clean spaces
        """
        try:
            self.logger.info("Standardizing station names to uppercase")
            
            changes_report = {}
            
            for col in ['Source_Station_Name', 'Destination_Station_Name', 'Train_Name']:
                if col not in self.df.columns:
                    continue
                
                original_sample = self.df[col].head(3).tolist()
                
                # Count changes
                before_double_spaces = self.df[col].str.contains(r'\s{2,}', regex=True, na=False).sum()
                before_lowercase = self.df[col].str.contains(r'[a-z]', regex=True, na=False).sum()
                
                # Standardization using vectorized Pandas string operations for better performance
                mask = self.df[col].notna()
                if mask.any():
                    self.df.loc[mask, col] = (
                        self.df.loc[mask, col]
                        .astype(str)
                        .str.strip()
                        .str.replace(r'\s+', ' ', regex=True)
                        .str.upper()
                    )
                
                after_double_spaces = self.df[col].str.contains(r'\s{2,}', regex=True, na=False).sum()
                after_lowercase = self.df[col].str.contains(r'[a-z]', regex=True, na=False).sum()
                
                changes_report[col] = {
                    'double_spaces_before': int(before_double_spaces),
                    'double_spaces_after': int(after_double_spaces),
                    'lowercase_before': int(before_lowercase),
                    'lowercase_after': int(after_lowercase),
                    'sample_before': original_sample,
                    'sample_after': self.df[col].head(3).tolist()
                }
            
            self.cleaning_report['standardization_changes'] = changes_report
            self.logger.info(f"Station standardization completed: {changes_report}")
            
            return self.df, changes_report
            
        except Exception as e:
            self.logger.error(f"Error standardizing station names: {e}", exc_info=True)
            return self.df, {}
    
    def remove_duplicates(self) -> pd.DataFrame:
        """Remove duplicate rows if any"""
        try:
            before = len(self.df)
            self.df = self.df.drop_duplicates()
            after = len(self.df)
            removed = before - after
            
            self.cleaning_report['duplicate_removal'] = int(removed)
            self.logger.info(f"Duplicate removal: {removed} duplicates removed")
            
            return self.df
        except Exception as e:
            self.logger.error(f"Error removing duplicates: {e}")
            return self.df
    
    def clean_all(self) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute full cleaning pipeline"""
        try:
            self.logger.info("Starting full cleaning pipeline")
            
            # Step 1: Identify missing
            missing_report = self.identify_missing_values()
            self.logger.info(f"Missing values identification:\n{missing_report}")
            
            # Step 2: Handle missing
            self.handle_missing_values(strategy='drop_or_fill')
            
            # Step 3: Clean day column (critical)
            self.clean_day_column()
            
            # Step 4: Standardize station names
            self.standardize_station_names()
            
            # Step 5: Remove duplicates
            self.remove_duplicates()
            
            # Final report
            self.cleaning_report['final_shape'] = self.df.shape
            self.cleaning_report['final_columns'] = list(self.df.columns)
            
            self.logger.info("Full cleaning pipeline completed")
            return self.df, self.cleaning_report
            
        except Exception as e:
            self.logger.error(f"Error in full cleaning pipeline: {e}", exc_info=True)
            return self.df, self.cleaning_report
    
    def save_cleaned_data(self, output_path: Path = CLEANED_DATA_PATH) -> bool:
        """Save cleaned data to CSV"""
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            self.df.to_csv(output_path, index=False)
            self.logger.info(f"Cleaned data saved to {output_path} - Shape: {self.df.shape}")
            return True
        except Exception as e:
            self.logger.error(f"Error saving cleaned data: {e}")
            return False


def clean_railway_data(df: pd.DataFrame, save_path: Path = CLEANED_DATA_PATH) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Convenience function to clean railway data"""
    cleaner = RailwayDataCleaner(df)
    cleaned_df, report = cleaner.clean_all()
    cleaner.save_cleaned_data(save_path)
    return cleaned_df, report
