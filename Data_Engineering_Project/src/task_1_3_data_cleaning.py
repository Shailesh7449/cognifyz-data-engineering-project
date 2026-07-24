"""
Task 1.3: Data Cleaning
Objective:
- Identify and handle missing values in the dataset
- Standardize the format of station names (e.g., make all names uppercase)
"""

import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import RAW_DATA_PATH, CLEANED_DATA_PATH
from src.data_loader import load_railway_data
from src.data_cleaning import RailwayDataCleaner, clean_railway_data
from src.utils import setup_logger

logger = setup_logger("Task_1_3")


def main():
    print("\n" + "="*70)
    print("TASK 1.3: DATA CLEANING")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Identify and handle missing values")
    print("- Standardize station names to UPPERCASE")
    print("- Fix critical dirty day values (Mondayd -> Monday)")
    print("- Produce cleaned_data.csv for downstream tasks")
    
    try:
        # Step 1: Load raw data
        print("\n" + "-"*70)
        print("STEP 1: LOADING RAW DATA")
        print("-"*70)
        df = load_railway_data()
        print(f"✓ Loaded raw data: {df.shape}")
        print(f"  Columns: {list(df.columns)}")
        
        # Step 2: Initialize cleaner
        print("\n" + "-"*70)
        print("STEP 2: IDENTIFYING MISSING VALUES")
        print("-"*70)
        cleaner = RailwayDataCleaner(df)
        missing_report = cleaner.identify_missing_values()
        print(missing_report.to_string(index=False))
        
        if missing_report['Total_Missing_Like'].sum() == 0:
            print("\n✓ No explicit NaN/empty missing values - but checking for logical dirty data")
        
        # Show dirty day values
        print("\nDirty 'days' values found (from Task 1.1):")
        print(df['days'].value_counts().to_string())
        
        # Show double spaces
        print("\nDouble-space station names (sample):")
        double_space_mask = df['Source_Station_Name'].str.contains(r'\s{2,}', regex=True, na=False)
        print(f"Count: {double_space_mask.sum()} rows")
        if double_space_mask.sum() > 0:
            print(df[double_space_mask][['Source_Station_Name', 'Destination_Station_Name']].head(3).to_string())
        
        # Show lowercase train names
        print("\nLowercase train names:")
        lower_mask = df['Train_Name'].str.contains(r'[a-z]', regex=True, na=False)
        print(f"Count: {lower_mask.sum()} rows")
        if lower_mask.sum() > 0:
            print(df[lower_mask][['Train_Name']].head().to_string())
        
        # Step 3: Handle missing values
        print("\n" + "-"*70)
        print("STEP 3: HANDLING MISSING VALUES")
        print("-"*70)
        print("Strategy: drop_or_fill (drop rows where Train_No missing, fill others with UNKNOWN)")
        df_after_missing = cleaner.handle_missing_values(strategy='drop_or_fill')
        print(f"✓ After missing handling: {df_after_missing.shape}")
        print(f"  Report: {cleaner.cleaning_report['missing_values_after']}")
        
        # Step 4: Clean day column
        print("\n" + "-"*70)
        print("STEP 4: CLEANING 'days' COLUMN (CRITICAL FIX)")
        print("-"*70)
        print("Fixing: 'Mondayd' -> 'Monday', 'Fridayd' -> 'Friday', etc.")
        df_after_day, day_changes = cleaner.clean_day_column()
        print(f"\nUnique before: {day_changes['unique_before']}")
        print(f"Unique after: {day_changes['unique_after']}")
        print(f"\nValue counts BEFORE:")
        for k, v in day_changes['value_counts_before'].items():
            print(f"  {k}: {v}")
        print(f"\nValue counts AFTER:")
        for k, v in day_changes['value_counts_after'].items():
            print(f"  {k}: {v}")
        
        if day_changes['invalid_after']:
            print(f"\n⚠ Still invalid after cleaning: {day_changes['invalid_after']}")
        else:
            print("\n✓ All days now standardized to 7 valid values!")
        
        # Step 5: Standardize station names
        print("\n" + "-"*70)
        print("STEP 5: STANDARDIZING STATION NAMES TO UPPERCASE")
        print("-"*70)
        print("Operations:")
        print("  - Strip leading/trailing whitespace")
        print("  - Replace multiple spaces with single space")
        print("  - Convert to UPPERCASE")
        df_after_std, std_report = cleaner.standardize_station_names()
        
        for col, report in std_report.items():
            print(f"\n{col}:")
            print(f"  Double spaces: {report['double_spaces_before']} -> {report['double_spaces_after']}")
            print(f"  Lowercase: {report['lowercase_before']} -> {report['lowercase_after']}")
            print(f"  Sample: {report['sample_before']} -> {report['sample_after']}")
        
        # Step 6: Remove duplicates
        print("\n" + "-"*70)
        print("STEP 6: REMOVING DUPLICATES")
        print("-"*70)
        df_final = cleaner.remove_duplicates()
        print(f"✓ Duplicates removed: {cleaner.cleaning_report['duplicate_removal']}")
        print(f"  Final shape: {df_final.shape}")
        
        # Step 7: Final validation
        print("\n" + "-"*70)
        print("STEP 7: FINAL VALIDATION & SAVING")
        print("-"*70)
        print(f"Original shape: {cleaner.cleaning_report['original_shape']}")
        print(f"Final shape: {df_final.shape}")
        print(f"Rows changed: {cleaner.cleaning_report['original_shape'][0] - df_final.shape[0]}")
        
        print("\nFinal missing values check:")
        final_missing = df_final.isnull().sum()
        print(final_missing.to_string())
        
        print("\nFinal unique days:")
        print(df_final['days'].unique())
        print(df_final['days'].value_counts().to_string())
        
        print("\nFinal station sample (should be all UPPER, single spaces):")
        print(df_final[['Source_Station_Name', 'Destination_Station_Name']].head(3).to_string())
        
        # Save cleaned data
        print(f"\nSaving cleaned data to: {CLEANED_DATA_PATH}")
        success = cleaner.save_cleaned_data(CLEANED_DATA_PATH)
        if success:
            print(f"✓ Successfully saved cleaned_data.csv")
            print(f"  Shape: {df_final.shape}")
        else:
            print(f"❌ Failed to save")
        
        # Save cleaning report to text file
        report_path = Path(__file__).parent.parent / "outputs" / "cleaning_report.txt"
        with open(report_path, 'w') as f:
            f.write("DATA CLEANING REPORT\n")
            f.write("="*50 + "\n")
            f.write(f"Original shape: {cleaner.cleaning_report['original_shape']}\n")
            f.write(f"Final shape: {df_final.shape}\n")
            f.write(f"\nDay cleaning:\n{day_changes}\n")
            f.write(f"\nStandardization:\n{std_report}\n")
        
        print(f"\nCleaning report saved to: {report_path}")
        
        print("\n" + "="*70)
        print("TASK 1.3 COMPLETED SUCCESSFULLY")
        print("="*70)
        
        return df_final, cleaner.cleaning_report
        
    except Exception as e:
        logger.error(f"Task 1.3 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return None, {}


if __name__ == "__main__":
    main()
