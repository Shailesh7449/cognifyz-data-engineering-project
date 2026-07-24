"""
Data Transformation Module - Level 2
Handles:
- Task 2.1: Data Filtering (specific days, specific station)
- Task 2.2: Grouping and Aggregation (count per source, avg per day)
- Task 2.3: Data Enrichment (Weekday/Weekend categorization)
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
from pathlib import Path

from .config import CLEANED_DATA_PATH, DAYS_ORDER
from .utils import setup_logger

logger = setup_logger(__name__)


class RailwayDataTransformer:
    """Professional transformer for railway data - Level 2 operations"""
    
    def __init__(self, dataframe: pd.DataFrame):
        self.df = dataframe.copy()
        self.logger = setup_logger(self.__class__.__name__)
    
    # ========== Task 2.1: Data Filtering ==========
    
    def filter_by_day(self, day: str) -> pd.DataFrame:
        """
        Filter trains operating on specific day (e.g., Saturday)
        Case-insensitive, handles cleaned data
        """
        try:
            # Standardize input day
            day_clean = str(day).strip().title()
            
            if day_clean not in DAYS_ORDER:
                self.logger.warning(f"Day '{day_clean}' not in valid days {DAYS_ORDER}, trying case-insensitive")
                # Try to match
                for valid_day in DAYS_ORDER:
                    if valid_day.lower() == day_clean.lower():
                        day_clean = valid_day
                        break
            
            filtered = self.df[self.df['days'] == day_clean].copy()
            self.logger.info(f"Filtered by day '{day_clean}': {len(filtered)} trains found")
            return filtered
            
        except Exception as e:
            self.logger.error(f"Error filtering by day {day}: {e}")
            return pd.DataFrame()
    
    def filter_by_days(self, days_list: List[str]) -> pd.DataFrame:
        """Filter by multiple days (e.g., weekend)"""
        try:
            # Standardize
            clean_days = [str(d).strip().title() for d in days_list]
            filtered = self.df[self.df['days'].isin(clean_days)].copy()
            self.logger.info(f"Filtered by days {clean_days}: {len(filtered)} trains")
            return filtered
        except Exception as e:
            self.logger.error(f"Error filtering by days {days_list}: {e}")
            return pd.DataFrame()
    
    def filter_by_source_station(self, station_name: str) -> pd.DataFrame:
        """
        Extract new dataframe for trains starting from specific station
        Case-insensitive, handles uppercase standardization
        """
        try:
            station_clean = str(station_name).strip().upper()
            # Remove extra spaces
            import re
            station_clean = re.sub(r'\s+', ' ', station_clean)
            
            filtered = self.df[self.df['Source_Station_Name'] == station_clean].copy()
            self.logger.info(f"Filtered by source station '{station_clean}': {len(filtered)} trains")
            return filtered
            
        except Exception as e:
            self.logger.error(f"Error filtering by source {station_name}: {e}")
            return pd.DataFrame()
    
    def filter_by_source_contains(self, station_partial: str) -> pd.DataFrame:
        """Filter where source station contains partial name (e.g., 'MUMBAI')"""
        try:
            partial = str(station_partial).strip().upper()
            mask = self.df['Source_Station_Name'].str.contains(partial, na=False, case=False)
            filtered = self.df[mask].copy()
            self.logger.info(f"Filter source contains '{partial}': {len(filtered)} trains")
            return filtered
        except Exception as e:
            self.logger.error(f"Error filtering source contains {station_partial}: {e}")
            return pd.DataFrame()
    
    # ========== Task 2.2: Grouping and Aggregation ==========
    
    def group_by_source_count(self) -> pd.DataFrame:
        """
        Group data by source station and count number of trains originating from each
        """
        try:
            grouped = self.df.groupby('Source_Station_Name').size().reset_index(name='Train_Count')
            grouped = grouped.sort_values('Train_Count', ascending=False).reset_index(drop=True)
            grouped['Percentage'] = (grouped['Train_Count'] / len(self.df) * 100).round(2)
            grouped['Rank'] = grouped.index + 1
            # Reorder columns
            grouped = grouped[['Rank', 'Source_Station_Name', 'Train_Count', 'Percentage']]
            
            self.logger.info(f"Grouped by source: {len(grouped)} unique source stations")
            return grouped
            
        except Exception as e:
            self.logger.error(f"Error grouping by source count: {e}")
            return pd.DataFrame()
    
    def average_trains_per_day_per_source(self) -> pd.DataFrame:
        """
        Find average number of trains per day for each source station
        Since dataset has one row per train per operating day (not daily count),
        average is interpreted as: For each source, how many trains operate on avg per day?
        Formula: total trains from source / 7 days OR count of operating days?
        
        Implementation 1: Avg trains per day = total trains from source / number of distinct days that source operates
        Implementation 2: Avg per day across week = total / 7
        
        We'll provide both for completeness
        """
        try:
            # Count total trains per source
            total_per_source = self.df.groupby('Source_Station_Name').size().reset_index(name='Total_Trains')
            
            # Count distinct days per source (how many days of week it operates)
            days_per_source = self.df.groupby('Source_Station_Name')['days'].nunique().reset_index(name='Distinct_Days_Operating')
            
            # Count trains per source per day
            trains_per_source_per_day = self.df.groupby(['Source_Station_Name', 'days']).size().reset_index(name='Trains_On_That_Day')
            
            # Avg trains per operating day for each source (mean of daily counts)
            avg_per_source = trains_per_source_per_day.groupby('Source_Station_Name')['Trains_On_That_Day'].agg(['mean', 'std', 'min', 'max']).reset_index()
            avg_per_source.columns = ['Source_Station_Name', 'Avg_Trains_Per_Operating_Day', 'Std_Trains', 'Min_Trains_Per_Day', 'Max_Trains_Per_Day']
            avg_per_source['Avg_Trains_Per_Operating_Day'] = avg_per_source['Avg_Trains_Per_Operating_Day'].round(2)
            
            # Merge
            result = total_per_source.merge(days_per_source, on='Source_Station_Name')
            result = result.merge(avg_per_source, on='Source_Station_Name')
            
            # Also calculate avg if distributed across 7 days
            result['Avg_Trains_Per_Calendar_Day'] = (result['Total_Trains'] / 7).round(2)
            result['Avg_Trains_Per_Distinct_Day'] = (result['Total_Trains'] / result['Distinct_Days_Operating']).round(2)
            
            result = result.sort_values('Total_Trains', ascending=False).reset_index(drop=True)
            
            self.logger.info(f"Calculated avg trains per day per source for {len(result)} stations")
            return result
            
        except Exception as e:
            self.logger.error(f"Error calculating avg trains per day per source: {e}", exc_info=True)
            return pd.DataFrame()
    
    def group_by_day_count(self) -> pd.DataFrame:
        """Group by day and count trains"""
        try:
            grouped = self.df.groupby('days').size().reset_index(name='Train_Count')
            # Order by DAYS_ORDER
            grouped['days'] = pd.Categorical(grouped['days'], categories=DAYS_ORDER, ordered=True)
            grouped = grouped.sort_values('days')
            grouped['Percentage'] = (grouped['Train_Count'] / len(self.df) * 100).round(2)
            grouped['Avg_Per_Source'] = (grouped['Train_Count'] / self.df['Source_Station_Name'].nunique()).round(2)
            
            self.logger.info(f"Grouped by day: {grouped.to_dict('records')}")
            return grouped
        except Exception as e:
            self.logger.error(f"Error grouping by day: {e}")
            return pd.DataFrame()
    
    # ========== Task 2.3: Data Enrichment ==========
    
    def enrich_day_category(self) -> pd.DataFrame:
        """
        Add new column categorizing trains based on operating days
        - Weekday: Monday-Friday
        - Weekend: Saturday-Sunday
        
        Also adds:
        - Is_Weekend boolean
        - Day_Type detailed
        - Is_Suburban heuristic (based on train name patterns)
        """
        try:
            df_enriched = self.df.copy()
            
            # Define weekday/weekend
            weekday = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
            weekend = ['Saturday', 'Sunday']
            
            def categorize_day(day):
                if day in weekday:
                    return 'Weekday'
                elif day in weekend:
                    return 'Weekend'
                else:
                    return 'Unknown'
            
            df_enriched['Day_Category'] = df_enriched['days'].apply(categorize_day)
            df_enriched['Is_Weekend'] = df_enriched['days'].isin(weekend)
            df_enriched['Is_Weekday'] = df_enriched['days'].isin(weekday)
            
            # Additional enrichment: Day number (1=Monday, 7=Sunday) - ISO weekday
            day_to_num = {day: i+1 for i, day in enumerate(DAYS_ORDER)}
            df_enriched['Day_Number'] = df_enriched['days'].map(day_to_num)
            
            # Enrichment: Suburban vs Long-distance heuristic using vectorized string operations
            name_upper = df_enriched['Train_Name'].astype(str).str.upper()
            
            suburban_pattern = 'EMU|LOCAL|PASS|MEMU|DEMU|RAIL CAR|SUBURBAN'
            long_dist_pattern = 'EXP|EXPRESS|MAIL|SF|SUPERFAST|RAJDHANI|SHATABDI|DURONTO|GARIB'
            
            conditions = [
                name_upper.str.contains(suburban_pattern, regex=True, na=False),
                name_upper.str.contains(long_dist_pattern, regex=True, na=False)
            ]
            
            df_enriched['Train_Type_Category'] = np.select(conditions, ['Suburban', 'Long_Distance'], default='Other')
            
            # Enrichment: Is_Major_Hub (source is in top 10 busiest)
            top_sources = df_enriched['Source_Station_Name'].value_counts().head(10).index.tolist()
            df_enriched['Is_Major_Hub_Source'] = df_enriched['Source_Station_Name'].isin(top_sources)
            
            self.logger.info(f"Enriched data: Added Day_Category, Is_Weekend, Day_Number, Train_Type_Category, Is_Major_Hub_Source")
            self.logger.info(f"Day_Category distribution:\n{df_enriched['Day_Category'].value_counts()}")
            
            return df_enriched
            
        except Exception as e:
            self.logger.error(f"Error enriching data: {e}", exc_info=True)
            return self.df.copy()
    
    def get_enrichment_summary(self, df_enriched: pd.DataFrame) -> Dict[str, Any]:
        """Get summary of enriched columns"""
        try:
            summary = {}
            
            if 'Day_Category' in df_enriched.columns:
                summary['day_category_counts'] = df_enriched['Day_Category'].value_counts().to_dict()
                summary['day_category_percentage'] = (df_enriched['Day_Category'].value_counts(normalize=True) * 100).round(2).to_dict()
            
            if 'Train_Type_Category' in df_enriched.columns:
                summary['train_type_counts'] = df_enriched['Train_Type_Category'].value_counts().to_dict()
            
            if 'Is_Weekend' in df_enriched.columns:
                summary['weekend_vs_weekday'] = {
                    'Weekend': int(df_enriched['Is_Weekend'].sum()),
                    'Weekday': int((~df_enriched['Is_Weekend']).sum())
                }
            
            return summary
        except Exception as e:
            self.logger.error(f"Error getting enrichment summary: {e}")
            return {}


def load_cleaned_data(cleaned_path: Path = CLEANED_DATA_PATH) -> pd.DataFrame:
    """Load cleaned data - convenience function"""
    try:
        df = pd.read_csv(cleaned_path)
        logger.info(f"Loaded cleaned data: {df.shape} from {cleaned_path}")
        return df
    except FileNotFoundError:
        logger.warning(f"Cleaned data not found at {cleaned_path}, trying raw path")
        from .config import RAW_DATA_PATH
        df = pd.read_csv(RAW_DATA_PATH)
        # Quick clean for fallback
        df['days'] = df['days'].str.rstrip('d').str.title()
        return df
    except Exception as e:
        logger.error(f"Error loading cleaned data: {e}")
        return pd.DataFrame()
