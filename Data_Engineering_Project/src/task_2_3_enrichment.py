"""
Task 2.3: Data Enrichment
Objective:
- Add a new column that categorizes trains based on their operating days (e.g., 'Weekday', 'Weekend')
"""

import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import OUTPUTS_DIR, CLEANED_DATA_PATH
from src.data_transformation import RailwayDataTransformer, load_cleaned_data
from src.utils import setup_logger

logger = setup_logger("Task_2_3")


def main():
    print("\n" + "="*70)
    print("TASK 2.3: DATA ENRICHMENT")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Add new column categorizing trains by operating days: Weekday/Weekend")
    print("- Additional enrichments: Train type, day number, major hub flag")
    print("- Provide business value through derived attributes")
    
    try:
        # Load cleaned data
        print("\n" + "-"*70)
        print("STEP 1: LOADING CLEANED DATA")
        print("-"*70)
        df = load_cleaned_data()
        print(f"✓ Loaded: {df.shape}")
        print(f"  Days: {df['days'].unique()}")
        
        transformer = RailwayDataTransformer(df)
        
        # Enrichment: Add day category
        print("\n" + "-"*70)
        print("STEP 2: ENRICHING - ADDING DAY CATEGORY (WEEKDAY/WEEKEND)")
        print("-"*70)
        df_enriched = transformer.enrich_day_category()
        
        print(f"✓ Enriched data shape: {df_enriched.shape}")
        print(f"  Original columns: {list(df.columns)}")
        print(f"  New columns: {[c for c in df_enriched.columns if c not in df.columns]}")
        
        # Show enriched sample
        print("\nSample enriched data (first 10):")
        display_cols = ['Train_No', 'Train_Name', 'Source_Station_Name', 'days', 
                       'Day_Category', 'Is_Weekend', 'Day_Number', 'Train_Type_Category', 'Is_Major_Hub_Source']
        # Ensure columns exist
        available_cols = [c for c in display_cols if c in df_enriched.columns]
        print(df_enriched[available_cols].head(10).to_string(index=False))
        
        # Enrichment summary
        print("\n" + "-"*70)
        print("STEP 3: ENRICHMENT SUMMARY STATISTICS")
        print("-"*70)
        summary = transformer.get_enrichment_summary(df_enriched)
        
        print("\nDay Category Distribution:")
        for cat, count in summary.get('day_category_counts', {}).items():
            pct = summary.get('day_category_percentage', {}).get(cat, 0)
            print(f"  {cat}: {count} trains ({pct}%)")
        
        print("\nTrain Type Category Distribution:")
        for cat, count in summary.get('train_type_counts', {}).items():
            pct = count / len(df_enriched) * 100
            print(f"  {cat}: {count} ({pct:.1f}%)")
        
        print("\nWeekend vs Weekday:")
        weekend_dict = summary.get('weekend_vs_weekday', {})
        for k, v in weekend_dict.items():
            print(f"  {k}: {v} ({v/len(df_enriched)*100:.1f}%)")
        
        # Additional enrichment: Cross-tab Day_Category vs Train_Type
        print("\n" + "-"*70)
        print("STEP 4: CROSS-TAB - DAY CATEGORY VS TRAIN TYPE")
        print("-"*70)
        if 'Day_Category' in df_enriched.columns and 'Train_Type_Category' in df_enriched.columns:
            crosstab = pd.crosstab(df_enriched['Day_Category'], df_enriched['Train_Type_Category'], margins=True)
            print(crosstab.to_string())
            
            crosstab_pct = pd.crosstab(df_enriched['Day_Category'], df_enriched['Train_Type_Category'], normalize='columns') * 100
            print("\nColumn-wise % (what % of each train type operates Weekday vs Weekend):")
            print(crosstab_pct.round(1).to_string())
        
        # Day Category by Top Sources
        print("\n" + "-"*70)
        print("STEP 5: DAY CATEGORY BY TOP SOURCE STATIONS")
        print("-"*70)
        top_5_sources = df_enriched['Source_Station_Name'].value_counts().head(5).index.tolist()
        print(f"Top 5 sources: {top_5_sources}")
        
        for source in top_5_sources:
            subset = df_enriched[df_enriched['Source_Station_Name'] == source]
            weekday_count = (subset['Day_Category'] == 'Weekday').sum()
            weekend_count = (subset['Day_Category'] == 'Weekend').sum()
            print(f"\n{source}: Total {len(subset)}, Weekday {weekday_count} ({weekday_count/len(subset)*100:.1f}%), Weekend {weekend_count} ({weekend_count/len(subset)*100:.1f}%)")
        
        # Detailed breakdown for CST-MUMBAI
        print("\n" + "-"*70)
        print("STEP 6: DETAILED - CST-MUMBAI WEEKDAY VS WEEKEND BREAKDOWN")
        print("-"*70)
        cst_enriched = df_enriched[df_enriched['Source_Station_Name'] == 'CST-MUMBAI']
        print(f"CST-MUMBAI total: {len(cst_enriched)}")
        print(f"\nBy Day Category:")
        print(cst_enriched['Day_Category'].value_counts().to_string())
        print(f"\nBy Day of Week:")
        print(cst_enriched['days'].value_counts().to_string())
        print(f"\nBy Train Type:")
        print(cst_enriched['Train_Type_Category'].value_counts().to_string())
        
        # Save enriched data
        print("\n" + "-"*70)
        print("STEP 7: SAVING ENRICHED DATA")
        print("-"*70)
        enriched_path = OUTPUTS_DIR / "enriched_data.csv"
        df_enriched.to_csv(enriched_path, index=False)
        print(f"✓ Enriched data saved to: {enriched_path}")
        print(f"  Shape: {df_enriched.shape}")
        print(f"  New columns: Day_Category, Is_Weekend, Is_Weekday, Day_Number, Train_Type_Category, Is_Major_Hub_Source")
        
        # Also save summary
        summary_records = []
        for cat, count in summary.get('day_category_counts', {}).items():
            summary_records.append({'Enrichment_Type': 'Day_Category', 'Category': cat, 'Count': count})
        for cat, count in summary.get('train_type_counts', {}).items():
            summary_records.append({'Enrichment_Type': 'Train_Type', 'Category': cat, 'Count': count})
        
        if summary_records:
            summary_df = pd.DataFrame(summary_records)
            summary_path = OUTPUTS_DIR / "enrichment_summary.csv"
            summary_df.to_csv(summary_path, index=False)
            print(f"✓ Enrichment summary saved to: {summary_path}")
        
        # Business insights from enrichment
        print("\n" + "-"*70)
        print("STEP 8: BUSINESS INSIGHTS FROM ENRICHMENT")
        print("-"*70)
        weekday_pct = summary.get('day_category_percentage', {}).get('Weekday', 0)
        weekend_pct = summary.get('day_category_percentage', {}).get('Weekend', 0)
        print(f"Network operates {weekday_pct:.1f}% on weekdays, {weekend_pct:.1f}% on weekends")
        print(f"Weekday trains: {summary.get('day_category_counts', {}).get('Weekday', 0)}")
        print(f"Weekend trains: {summary.get('day_category_counts', {}).get('Weekend', 0)}")
        
        train_types = summary.get('train_type_counts', {})
        suburban_pct = train_types.get('Suburban', 0) / len(df_enriched) * 100
        long_dist_pct = train_types.get('Long_Distance', 0) / len(df_enriched) * 100
        print(f"\nSuburban trains: {train_types.get('Suburban', 0)} ({suburban_pct:.1f}%) - Likely EMU/MEMU/DEMU")
        print(f"Long-distance: {train_types.get('Long_Distance', 0)} ({long_dist_pct:.1f}%) - Express, Mail, Rajdhani etc")
        print(f"Other: {train_types.get('Other', 0)}")
        
        if suburban_pct > 40:
            print(f"\n⚠ Dataset is {suburban_pct:.1f}% suburban - heavily weighted to urban transit")
            print(f"  Recommend segment analysis: Suburban vs Long-distance separately for meaningful insights")
        
        print("\n" + "="*70)
        print("TASK 2.3 COMPLETED SUCCESSFULLY")
        print("="*70)
        
        return df_enriched, summary
        
    except Exception as e:
        logger.error(f"Task 2.3 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return None, {}


if __name__ == "__main__":
    main()
