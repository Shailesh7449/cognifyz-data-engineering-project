"""
Task 2.2: Grouping and Aggregation
Objective:
- Group the data by source station and count the number of trains originating from each station
- Find the average number of trains per day for each source station
"""

import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import OUTPUTS_DIR
from src.data_transformation import RailwayDataTransformer, load_cleaned_data
from src.utils import setup_logger

logger = setup_logger("Task_2_2")


def main():
    print("\n" + "="*70)
    print("TASK 2.2: GROUPING AND AGGREGATION")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Group by source station and count trains per station")
    print("- Find average number of trains per day for each source")
    
    try:
        # Load cleaned data
        print("\n" + "-"*70)
        print("STEP 1: LOADING CLEANED DATA")
        print("-"*70)
        df = load_cleaned_data()
        print(f"✓ Loaded: {df.shape}")
        
        transformer = RailwayDataTransformer(df)
        
        # Grouping 1: Count per source
        print("\n" + "-"*70)
        print("STEP 2: GROUP BY SOURCE STATION - COUNT TRAINS")
        print("-"*70)
        source_counts = transformer.group_by_source_count()
        print(f"✓ Found {len(source_counts)} unique source stations")
        print("\nTop 15 stations by train count:")
        print(source_counts.head(15).to_string(index=False))
        
        print("\nBottom 5 stations (least trains):")
        print(source_counts.tail(5).to_string(index=False))
        
        # Save
        source_counts_path = OUTPUTS_DIR / "trains_per_source_station.csv"
        source_counts.to_csv(source_counts_path, index=False)
        print(f"\n✓ Saved to: {source_counts_path}")
        
        # Statistics on counts
        print("\n" + "-"*70)
        print("STEP 3: DESCRIPTIVE STATS ON TRAIN COUNTS PER SOURCE")
        print("-"*70)
        print(source_counts['Train_Count'].describe().to_string())
        print(f"\nMedian trains per source: {source_counts['Train_Count'].median()}")
        print(f"Mode: {source_counts['Train_Count'].mode().iloc[0]} trains per source appears most")
        print(f"Sources with only 1 train: {(source_counts['Train_Count']==1).sum()} stations")
        print(f"Sources with >100 trains: {(source_counts['Train_Count']>100).sum()} stations (major hubs)")
        
        # Grouping 2: Avg trains per day per source
        print("\n" + "-"*70)
        print("STEP 4: AVERAGE TRAINS PER DAY PER SOURCE STATION")
        print("-"*70)
        avg_per_source = transformer.average_trains_per_day_per_source()
        print(f"✓ Calculated for {len(avg_per_source)} source stations")
        print("\nTop 15 by total trains with averages:")
        print(avg_per_source.head(15)[[
            'Source_Station_Name', 'Total_Trains', 'Distinct_Days_Operating',
            'Avg_Trains_Per_Operating_Day', 'Avg_Trains_Per_Calendar_Day',
            'Min_Trains_Per_Day', 'Max_Trains_Per_Day'
        ]].to_string(index=False))
        
        # Save
        avg_path = OUTPUTS_DIR / "avg_trains_per_day_per_source.csv"
        avg_per_source.to_csv(avg_path, index=False)
        print(f"\n✓ Saved to: {avg_path}")
        
        # Insight: Sources operating all 7 days vs limited days
        print("\n" + "-"*70)
        print("STEP 5: OPERATING DAYS ANALYSIS PER SOURCE")
        print("-"*70)
        print("How many days a week does each source operate?")
        days_dist = avg_per_source['Distinct_Days_Operating'].value_counts().sort_index()
        print(days_dist.to_string())
        print(f"\nSources operating all 7 days: {(avg_per_source['Distinct_Days_Operating']==7).sum()} / {len(avg_per_source)} ({(avg_per_source['Distinct_Days_Operating']==7).mean()*100:.1f}%)")
        print(f"Sources operating only 1 day: {(avg_per_source['Distinct_Days_Operating']==1).sum()}")
        
        # Grouping 3: Also group by day (to show daily totals)
        print("\n" + "-"*70)
        print("STEP 6: GROUP BY DAY - TOTAL TRAINS PER DAY")
        print("-"*70)
        day_counts = transformer.group_by_day_count()
        print(day_counts.to_string(index=False))
        
        day_counts_path = OUTPUTS_DIR / "trains_per_day.csv"
        day_counts.to_csv(day_counts_path, index=False)
        print(f"\n✓ Saved to: {day_counts_path}")
        
        # Combined aggregation: Source + Day pivot
        print("\n" + "-"*70)
        print("STEP 7: PIVOT - TRAINS PER SOURCE PER DAY (Crosstab Sample)")
        print("-"*70)
        # For top 5 sources, show daily breakdown
        top_5_sources = source_counts.head(5)['Source_Station_Name'].tolist()
        print(f"Top 5 sources: {top_5_sources}")
        
        pivot_top5 = df[df['Source_Station_Name'].isin(top_5_sources)].groupby(
            ['Source_Station_Name', 'days']
        ).size().unstack(fill_value=0)
        
        # Reorder columns by DAYS_ORDER
        from src.config import DAYS_ORDER
        # Ensure all days present
        for day in DAYS_ORDER:
            if day not in pivot_top5.columns:
                pivot_top5[day] = 0
        pivot_top5 = pivot_top5[DAYS_ORDER]
        
        print("\nDaily breakdown for Top 5 sources:")
        print(pivot_top5.to_string())
        
        pivot_path = OUTPUTS_DIR / "pivot_source_day_top5.csv"
        pivot_top5.to_csv(pivot_path)
        print(f"\n✓ Saved pivot to: {pivot_path}")
        
        # Final summary
        print("\n" + "-"*70)
        print("STEP 8: AGGREGATION SUMMARY & INSIGHTS")
        print("-"*70)
        print(f"Total unique sources: {len(source_counts)}")
        print(f"Mean trains per source: {source_counts['Train_Count'].mean():.2f}")
        print(f"Major hubs (>100 trains): {top_5_sources}")
        print(f"Busiest day overall: {day_counts.loc[day_counts['Train_Count'].idxmax(), 'days']} ({day_counts['Train_Count'].max()} trains)")
        print(f"Quietest day: {day_counts.loc[day_counts['Train_Count'].idxmin(), 'days']} ({day_counts['Train_Count'].min()} trains)")
        
        print("\n" + "="*70)
        print("TASK 2.2 COMPLETED SUCCESSFULLY")
        print("="*70)
        
        return df, source_counts, avg_per_source, day_counts
        
    except Exception as e:
        logger.error(f"Task 2.2 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return None, pd.DataFrame(), pd.DataFrame(), pd.DataFrame()


if __name__ == "__main__":
    main()
