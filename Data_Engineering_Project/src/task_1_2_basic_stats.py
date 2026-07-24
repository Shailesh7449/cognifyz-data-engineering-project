"""
Task 1.2: Basic Statistics
Objective:
- Calculate basic statistics such as number of trains, unique source stations, unique destination stations
- Find the most common source and destination stations
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict, Any

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import RAW_DATA_PATH, OUTPUTS_DIR
from src.data_loader import load_railway_data
from src.data_inspector import RailwayDataInspector
from src.utils import setup_logger

logger = setup_logger("Task_1_2")


class BasicStatisticsAnalyzer:
    """Professional analyzer for basic railway statistics"""
    
    def __init__(self, dataframe: pd.DataFrame):
        self.df = dataframe.copy()
        self.logger = setup_logger(self.__class__.__name__)
    
    def calculate_train_counts(self) -> Dict[str, int]:
        """Calculate train count statistics"""
        try:
            counts = {
                'total_records': len(self.df),
                'unique_train_numbers': self.df['Train_No'].nunique(),
                'unique_train_names': self.df['Train_Name'].nunique(),
                'duplicate_train_numbers': len(self.df) - self.df['Train_No'].nunique()
            }
            return counts
        except Exception as e:
            self.logger.error(f"Error calculating train counts: {e}")
            return {}
    
    def calculate_station_statistics(self) -> Dict[str, Any]:
        """Calculate source and destination station statistics"""
        try:
            stats = {
                'unique_source_stations': self.df['Source_Station_Name'].nunique(),
                'unique_destination_stations': self.df['Destination_Station_Name'].nunique(),
                'total_unique_stations': pd.concat([
                    self.df['Source_Station_Name'], 
                    self.df['Destination_Station_Name']
                ]).nunique(),
                'stations_both_source_and_destination': len(
                    set(self.df['Source_Station_Name']) & set(self.df['Destination_Station_Name'])
                )
            }
            return stats
        except Exception as e:
            self.logger.error(f"Error calculating station stats: {e}")
            return {}
    
    def get_most_common_stations(self, top_n: int = 10) -> Dict[str, pd.DataFrame]:
        """Find most common source and destination stations"""
        try:
            result = {}
            
            # Most common source
            source_counts = self.df['Source_Station_Name'].value_counts().head(top_n).reset_index()
            source_counts.columns = ['Station_Name', 'Train_Count']
            source_counts['Percentage'] = (source_counts['Train_Count'] / len(self.df) * 100).round(2)
            result['most_common_source'] = source_counts
            
            # Most common destination
            dest_counts = self.df['Destination_Station_Name'].value_counts().head(top_n).reset_index()
            dest_counts.columns = ['Station_Name', 'Train_Count']
            dest_counts['Percentage'] = (dest_counts['Train_Count'] / len(self.df) * 100).round(2)
            result['most_common_destination'] = dest_counts
            
            # Most common routes (source-destination pairs)
            route_counts = self.df.groupby(['Source_Station_Name', 'Destination_Station_Name']).size().reset_index(name='Count')
            route_counts = route_counts.sort_values('Count', ascending=False).head(top_n)
            result['most_common_routes'] = route_counts
            
            # Most common train operating days
            day_counts = self.df['days'].value_counts().reset_index()
            day_counts.columns = ['Day', 'Train_Count']
            day_counts['Percentage'] = (day_counts['Train_Count'] / len(self.df) * 100).round(2)
            result['day_distribution'] = day_counts
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error getting most common stations: {e}")
            return {}
    
    def calculate_comprehensive_stats(self) -> Dict[str, Any]:
        """Calculate all statistics in one go"""
        try:
            train_counts = self.calculate_train_counts()
            station_stats = self.calculate_station_statistics()
            common_stats = self.get_most_common_stations()
            
            comprehensive = {
                **train_counts,
                **station_stats,
                'most_common_source_station': common_stats['most_common_source'].iloc[0]['Station_Name'] if 'most_common_source' in common_stats and not common_stats['most_common_source'].empty else None,
                'most_common_source_count': common_stats['most_common_source'].iloc[0]['Train_Count'] if 'most_common_source' in common_stats and not common_stats['most_common_source'].empty else 0,
                'most_common_destination_station': common_stats['most_common_destination'].iloc[0]['Station_Name'] if 'most_common_destination' in common_stats and not common_stats['most_common_destination'].empty else None,
                'most_common_destination_count': common_stats['most_common_destination'].iloc[0]['Train_Count'] if 'most_common_destination' in common_stats and not common_stats['most_common_destination'].empty else 0,
            }
            
            return comprehensive, common_stats
            
        except Exception as e:
            self.logger.error(f"Error calculating comprehensive stats: {e}")
            return {}, {}
    
    def save_analysis_results(self, output_path: Path = OUTPUTS_DIR / "analysis_results.csv"):
        """Save analysis results to CSV for Task outputs"""
        try:
            comprehensive, common_stats = self.calculate_comprehensive_stats()
            
            # Create summary dataframe
            summary_data = []
            for key, value in comprehensive.items():
                if isinstance(value, (int, float, str)):
                    summary_data.append({'Metric': key, 'Value': value})
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_csv(output_path, index=False)
            self.logger.info(f"Analysis results saved to {output_path}")
            return summary_df
        except Exception as e:
            self.logger.error(f"Error saving analysis results: {e}")
            return pd.DataFrame()


def main():
    print("\n" + "="*70)
    print("TASK 1.2: BASIC STATISTICS")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Calculate number of trains, unique source & destination stations")
    print("- Find most common source and destination stations")
    print("- Provide detailed distribution insights")
    
    try:
        print("\n" + "-"*70)
        print("STEP 1: LOADING DATA")
        print("-"*70)
        df = load_railway_data()
        print(f"✓ Loaded {len(df)} records")
        
        analyzer = BasicStatisticsAnalyzer(df)
        
        print("\n" + "-"*70)
        print("STEP 2: TRAIN COUNTS")
        print("-"*70)
        train_counts = analyzer.calculate_train_counts()
        for k, v in train_counts.items():
            print(f"{k}: {v}")
        
        print("\n" + "-"*70)
        print("STEP 3: STATION STATISTICS")
        print("-"*70)
        station_stats = analyzer.calculate_station_statistics()
        for k, v in station_stats.items():
            print(f"{k}: {v}")
        
        print("\n" + "-"*70)
        print("STEP 4: MOST COMMON SOURCE STATIONS (TOP 10)")
        print("-"*70)
        common = analyzer.get_most_common_stations(top_n=10)
        print(common['most_common_source'].to_string(index=False))
        
        print("\n" + "-"*70)
        print("STEP 5: MOST COMMON DESTINATION STATIONS (TOP 10)")
        print("-"*70)
        print(common['most_common_destination'].to_string(index=False))
        
        print("\n" + "-"*70)
        print("STEP 6: MOST COMMON ROUTES (TOP 10)")
        print("-"*70)
        print(common['most_common_routes'].to_string(index=False))
        
        print("\n" + "-"*70)
        print("STEP 7: DAY DISTRIBUTION")
        print("-"*70)
        print(common['day_distribution'].to_string(index=False))
        
        print("\n" + "-"*70)
        print("STEP 8: COMPREHENSIVE SUMMARY")
        print("-"*70)
        comprehensive, _ = analyzer.calculate_comprehensive_stats()
        for k, v in comprehensive.items():
            if isinstance(v, (int, float, str)):
                print(f"  {k}: {v}")
        
        # Save results
        print("\n" + "-"*70)
        print("STEP 9: SAVING ANALYSIS RESULTS")
        print("-"*70)
        analyzer.save_analysis_results()
        print(f"✓ Saved to {OUTPUTS_DIR / 'analysis_results.csv'}")
        
        print("\n" + "="*70)
        print("TASK 1.2 COMPLETED SUCCESSFULLY")
        print("="*70)
        
        return df, comprehensive, common
        
    except Exception as e:
        logger.error(f"Task 1.2 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return None, {}, {}


if __name__ == "__main__":
    main()
