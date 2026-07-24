"""
Data Inspector Module - Task 1.1 & 1.2
Professional data inspection with detailed structure analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, Any
from pathlib import Path

from .utils import setup_logger

logger = setup_logger(__name__)


class RailwayDataInspector:
    """Professional data inspector for railway dataset"""
    
    def __init__(self, dataframe: pd.DataFrame):
        self.df = dataframe.copy()
        self.logger = setup_logger(self.__class__.__name__)
    
    def get_basic_info(self) -> Dict[str, Any]:
        """Get basic dataset information"""
        try:
            info = {
                "shape": self.df.shape,
                "rows": self.df.shape[0],
                "columns": self.df.shape[1],
                "column_names": list(self.df.columns),
                "memory_usage_mb": self.df.memory_usage(deep=True).sum() / (1024 * 1024)
            }
            return info
        except Exception as e:
            self.logger.error(f"Error getting basic info: {e}")
            return {}
    
    def get_data_types(self) -> pd.DataFrame:
        """Get detailed data types information"""
        try:
            dtype_info = pd.DataFrame({
                'Column': self.df.columns,
                'Data_Type': self.df.dtypes.values,
                'Non_Null_Count': self.df.count().values,
                'Null_Count': self.df.isnull().sum().values,
                'Null_Percentage': (self.df.isnull().sum() / len(self.df) * 100).values
            })
            return dtype_info
        except Exception as e:
            self.logger.error(f"Error getting data types: {e}")
            return pd.DataFrame()
    
    def get_missing_values_report(self) -> pd.DataFrame:
        """Generate comprehensive missing values report"""
        try:
            missing = self.df.isnull().sum()
            missing_percent = (missing / len(self.df)) * 100
            
            # Also check for empty strings and whitespace-only strings
            empty_strings = {}
            for col in self.df.select_dtypes(include=['object']).columns:
                empty_strings[col] = (self.df[col].astype(str).str.strip() == '').sum()
            
            report = pd.DataFrame({
                'Column': self.df.columns,
                'Missing_Values': missing.values,
                'Missing_Percentage': missing_percent.values,
                'Empty_Strings': [empty_strings.get(col, 0) for col in self.df.columns]
            })
            report = report[report['Missing_Values'] > 0] if report['Missing_Values'].sum() > 0 else report
            # If no nulls, return full overview
            if report['Missing_Values'].sum() == 0:
                report = pd.DataFrame({
                    'Column': self.df.columns,
                    'Missing_Values': missing.values,
                    'Missing_Percentage': missing_percent.values,
                    'Empty_Strings': [empty_strings.get(col, 0) for col in self.df.columns]
                })
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating missing values report: {e}")
            return pd.DataFrame()
    
    def display_first_n_rows(self, n: int = 10) -> pd.DataFrame:
        """Display first N rows with logging"""
        try:
            self.logger.info(f"Displaying first {n} rows")
            return self.df.head(n)
        except Exception as e:
            self.logger.error(f"Error displaying first {n} rows: {e}")
            return pd.DataFrame()
    
    def get_unique_counts(self) -> Dict[str, Any]:
        """Get unique counts for key columns - Task 1.2"""
        try:
            unique_info = {}
            
            # Numeric stats
            unique_info['total_trains'] = self.df['Train_No'].nunique() if 'Train_No' in self.df.columns else len(self.df)
            unique_info['total_rows'] = len(self.df)
            
            # Categorical unique counts
            for col in ['Source_Station_Name', 'Destination_Station_Name', 'days']:
                if col in self.df.columns:
                    unique_info[f'unique_{col}'] = self.df[col].nunique()
                    unique_info[f'{col}_list_sample'] = self.df[col].unique()[:5].tolist()
            
            return unique_info
        except Exception as e:
            self.logger.error(f"Error getting unique counts: {e}")
            return {}
    
    def get_most_common(self, column: str, top_n: int = 5) -> pd.DataFrame:
        """Get most common values in a column"""
        try:
            if column not in self.df.columns:
                self.logger.warning(f"Column {column} not found")
                return pd.DataFrame()
            
            common = self.df[column].value_counts().head(top_n).reset_index()
            common.columns = [column, 'Count']
            return common
        except Exception as e:
            self.logger.error(f"Error getting most common for {column}: {e}")
            return pd.DataFrame()
    
    def get_basic_statistics(self) -> Dict[str, Any]:
        """Calculate basic statistics - Task 1.2"""
        try:
            stats = {}
            
            # Total counts
            stats['total_trains'] = len(self.df)
            stats['unique_train_numbers'] = self.df['Train_No'].nunique()
            stats['unique_source_stations'] = self.df['Source_Station_Name'].nunique()
            stats['unique_destination_stations'] = self.df['Destination_Station_Name'].nunique()
            stats['unique_days'] = self.df['days'].nunique()
            
            # Most common
            if 'Source_Station_Name' in self.df.columns:
                stats['most_common_source'] = self.df['Source_Station_Name'].mode().iloc[0]
                stats['most_common_source_count'] = self.df['Source_Station_Name'].value_counts().iloc[0]
            
            if 'Destination_Station_Name' in self.df.columns:
                stats['most_common_destination'] = self.df['Destination_Station_Name'].mode().iloc[0]
                stats['most_common_destination_count'] = self.df['Destination_Station_Name'].value_counts().iloc[0]
            
            if 'days' in self.df.columns:
                stats['most_common_day'] = self.df['days'].mode().iloc[0]
                stats['day_distribution'] = self.df['days'].value_counts().to_dict()
            
            return stats
        except Exception as e:
            self.logger.error(f"Error calculating basic statistics: {e}")
            return {}
    
    def generate_inspection_report(self) -> str:
        """Generate comprehensive inspection report"""
        try:
            basic_info = self.get_basic_info()
            dtypes = self.get_data_types()
            missing = self.get_missing_values_report()
            stats = self.get_basic_statistics()
            
            report = f"""
=== RAILWAY DATA INSPECTION REPORT ===

1. DATASET OVERVIEW:
   - Rows: {basic_info.get('rows', 'N/A')}
   - Columns: {basic_info.get('columns', 'N/A')}
   - Memory Usage: {basic_info.get('memory_usage_mb', 0):.2f} MB
   - Columns: {basic_info.get('column_names', [])}

2. DATA TYPES:
{dtypes.to_string() if not dtypes.empty else 'No data'}

3. MISSING VALUES:
{missing.to_string() if not missing.empty else 'No missing values found'}

4. BASIC STATISTICS:
   - Total Trains (rows): {stats.get('total_trains', 'N/A')}
   - Unique Train Numbers: {stats.get('unique_train_numbers', 'N/A')}
   - Unique Source Stations: {stats.get('unique_source_stations', 'N/A')}
   - Unique Destination Stations: {stats.get('unique_destination_stations', 'N/A')}
   - Most Common Source: {stats.get('most_common_source', 'N/A')} ({stats.get('most_common_source_count', 0)} trains)
   - Most Common Destination: {stats.get('most_common_destination', 'N/A')} ({stats.get('most_common_destination_count', 0)} trains)
   - Day Distribution: {stats.get('day_distribution', {})}

"""
            return report
        except Exception as e:
            self.logger.error(f"Error generating inspection report: {e}")
            return f"Error generating report: {e}"


if __name__ == "__main__":
    from .data_loader import load_railway_data
    df = load_railway_data()
    inspector = RailwayDataInspector(df)
    print(inspector.generate_inspection_report())
    print("\nFirst 10 rows:")
    print(inspector.display_first_n_rows(10))
