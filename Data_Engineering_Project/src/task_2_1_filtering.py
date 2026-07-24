"""
Task 2.1: Data Filtering
Objective:
- Filter the data to show trains that operate on specific days (e.g., only on Saturdays)
- Extract and create a new dataframe for trains that start from a specific station
"""

import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import CLEANED_DATA_PATH, OUTPUTS_DIR
from src.data_transformation import RailwayDataTransformer, load_cleaned_data
from src.utils import setup_logger

logger = setup_logger("Task_2_1")


def main():
    print("\n" + "="*70)
    print("TASK 2.1: DATA FILTERING")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Filter trains operating on specific days (e.g., Saturdays)")
    print("- Extract dataframe for trains starting from specific station")
    print("- Demonstrate flexible filtering capabilities")
    
    try:
        # Load cleaned data
        print("\n" + "-"*70)
        print("STEP 1: LOADING CLEANED DATA")
        print("-"*70)
        df = load_cleaned_data()
        print(f"✓ Loaded cleaned data: {df.shape}")
        print(f"  Columns: {list(df.columns)}")
        
        transformer = RailwayDataTransformer(df)
        
        # Filtering 1: Saturday trains
        print("\n" + "-"*70)
        print("STEP 2: FILTER - TRAINS OPERATING ON SATURDAY")
        print("-"*70)
        saturday_trains = transformer.filter_by_day('Saturday')
        print(f"✓ Found {len(saturday_trains)} trains operating on Saturday")
        print(f"  Percentage of total: {len(saturday_trains)/len(df)*100:.2f}%")
        print("\nSample (first 10 Saturday trains):")
        print(saturday_trains.head(10)[['Train_No', 'Train_Name', 'Source_Station_Name', 'Destination_Station_Name', 'days']].to_string(index=False))
        
        # Save Saturday trains
        saturday_path = OUTPUTS_DIR / "saturday_trains.csv"
        saturday_trains.to_csv(saturday_path, index=False)
        print(f"\n✓ Saved Saturday trains to: {saturday_path}")
        
        # Filtering 2: Multiple examples - Weekend trains
        print("\n" + "-"*70)
        print("STEP 3: FILTER - WEEKEND TRAINS (SATURDAY + SUNDAY)")
        print("-"*70)
        weekend_trains = transformer.filter_by_days(['Saturday', 'Sunday'])
        print(f"✓ Found {len(weekend_trains)} weekend trains")
        print(f"  Breakdown:")
        print(weekend_trains['days'].value_counts().to_string())
        
        # Filtering 3: Trains from specific station - Example CST-MUMBAI
        print("\n" + "-"*70)
        print("STEP 4: FILTER - TRAINS STARTING FROM SPECIFIC STATION")
        print("-"*70)
        print("Example 1: CST-MUMBAI (busiest station from Task 1.2)")
        cstm_trains = transformer.filter_by_source_station('CST-MUMBAI')
        print(f"✓ Found {len(cstm_trains)} trains originating from CST-MUMBAI")
        print(f"  Percentage: {len(cstm_trains)/len(df)*100:.2f}%")
        print("\nSample CST-MUMBAI trains:")
        print(cstm_trains.head(10)[['Train_No', 'Train_Name', 'Destination_Station_Name', 'days']].to_string(index=False))
        
        cstm_path = OUTPUTS_DIR / "trains_from_CST_MUMBAI.csv"
        cstm_trains.to_csv(cstm_path, index=False)
        print(f"\n✓ Saved to: {cstm_path}")
        
        # Example 2: NEW DELHI
        print("\n" + "-"*70)
        print("Example 2: NEW DELHI (major hub)")
        print("-"*70)
        ndls_trains = transformer.filter_by_source_station('NEW DELHI')
        print(f"✓ Found {len(ndls_trains)} trains from NEW DELHI")
        print(f"  Destinations sample: {ndls_trains['Destination_Station_Name'].unique()[:5]}")
        print("\nSample:")
        print(ndls_trains.head(5)[['Train_No', 'Train_Name', 'Destination_Station_Name', 'days']].to_string(index=False))
        
        # Example 3: Filter with contains - All Mumbai stations
        print("\n" + "-"*70)
        print("Example 3: FILTER - ALL MUMBAI STATIONS (contains 'MUMBAI')")
        print("-"*70)
        mumbai_trains = transformer.filter_by_source_contains('MUMBAI')
        print(f"✓ Found {len(mumbai_trains)} trains from stations containing 'MUMBAI'")
        print(f"  Unique Mumbai sources: {mumbai_trains['Source_Station_Name'].nunique()}")
        print(f"  List: {mumbai_trains['Source_Station_Name'].unique()}")
        
        # Example 4: Friday + CST-MUMBAI combined filter
        print("\n" + "-"*70)
        print("STEP 5: COMBINED FILTER - FRIDAY TRAINS FROM CST-MUMBAI")
        print("-"*70)
        friday_cstm = df[(df['days'] == 'Friday') & (df['Source_Station_Name'] == 'CST-MUMBAI')]
        print(f"✓ Found {len(friday_cstm)} trains: Friday AND from CST-MUMBAI")
        print(friday_cstm.head(5)[['Train_No', 'Train_Name', 'Destination_Station_Name', 'days']].to_string(index=False))
        
        # Example 5: Complex filter - Long distance from Howrah on Monday
        print("\n" + "-"*70)
        print("STEP 6: COMPLEX FILTER - MONDAY TRAINS FROM HOWRAH JN.")
        print("-"*70)
        monday_howrah = df[(df['days'] == 'Monday') & (df['Source_Station_Name'] == 'HOWRAH JN.')]
        print(f"✓ Found {len(monday_howrah)} trains from HOWRAH JN. on Monday")
        print(monday_howrah.head(5)[['Train_No', 'Train_Name', 'Destination_Station_Name']].to_string(index=False))
        
        # Summary statistics for all filtering operations
        print("\n" + "-"*70)
        print("STEP 7: FILTERING SUMMARY STATISTICS")
        print("-"*70)
        filtering_summary = {
            'Total_Trains': len(df),
            'Saturday_Trains': len(saturday_trains),
            'Weekend_Trains': len(weekend_trains),
            'CST_MUMBAI_Trains': len(cstm_trains),
            'NEW_DELHI_Trains': len(ndls_trains),
            'MUMBAI_Containing_Trains': len(mumbai_trains),
            'Friday_CST_MUMBAI': len(friday_cstm),
            'Monday_HOWRAH': len(monday_howrah)
        }
        
        for key, value in filtering_summary.items():
            pct = (value / len(df) * 100) if 'Total' not in key else 100
            print(f"  {key}: {value} ({pct:.1f}%)")
        
        # Save filtering summary
        summary_df = pd.DataFrame(list(filtering_summary.items()), columns=['Filter_Type', 'Train_Count'])
        summary_df['Percentage'] = (summary_df['Train_Count'] / len(df) * 100).round(2)
        summary_path = OUTPUTS_DIR / "filtering_summary.csv"
        summary_df.to_csv(summary_path, index=False)
        print(f"\n✓ Filtering summary saved to: {summary_path}")
        
        print("\n" + "="*70)
        print("TASK 2.1 COMPLETED SUCCESSFULLY")
        print("="*70)
        
        return df, {
            'saturday': saturday_trains,
            'weekend': weekend_trains,
            'cstm': cstm_trains,
            'ndls': ndls_trains,
            'mumbai': mumbai_trains
        }
        
    except Exception as e:
        logger.error(f"Task 2.1 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return None, {}


if __name__ == "__main__":
    main()
