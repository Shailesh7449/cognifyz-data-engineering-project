"""
Task 1.1: Load and Inspect Data
Objective: Load the dataset and display the first 10 rows.
            Understand basic structure including data types and missing values.
"""

import sys
from pathlib import Path
import pandas as pd

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import RAW_DATA_PATH
from src.data_loader import load_railway_data, RailwayDataLoader
from src.data_inspector import RailwayDataInspector
from src.utils import setup_logger

logger = setup_logger("Task_1_1")


def main():
    """Execute Task 1.1"""
    logger.info("="*60)
    logger.info("STARTING TASK 1.1: LOAD AND INSPECT DATA")
    logger.info("="*60)
    
    print("\n" + "="*70)
    print("TASK 1.1: LOAD AND INSPECT DATA")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Load the railway dataset")
    print("- Display first 10 rows")
    print("- Understand basic structure: data types, missing values, shape")
    print("- Generate professional inspection report")
    
    try:
        # Step 1: Load data
        print("\n" + "-"*70)
        print("STEP 1: LOADING DATASET")
        print("-"*70)
        print(f"Loading from: {RAW_DATA_PATH}")
        
        df = load_railway_data()
        
        print(f"\n✓ Successfully loaded!")
        print(f"  Shape: {df.shape}")
        
        # Step 2: Display first 10 rows
        print("\n" + "-"*70)
        print("STEP 2: FIRST 10 ROWS")
        print("-"*70)
        inspector = RailwayDataInspector(df)
        first_10 = inspector.display_first_n_rows(10)
        print(first_10.to_string())
        
        # Step 3: Basic Info
        print("\n" + "-"*70)
        print("STEP 3: BASIC DATASET STRUCTURE")
        print("-"*70)
        basic_info = inspector.get_basic_info()
        print(f"Rows: {basic_info['rows']}")
        print(f"Columns: {basic_info['columns']}")
        print(f"Column Names: {basic_info['column_names']}")
        print(f"Memory Usage: {basic_info['memory_usage_mb']:.2f} MB")
        
        # Step 4: Data Types
        print("\n" + "-"*70)
        print("STEP 4: DATA TYPES & NON-NULL COUNTS")
        print("-"*70)
        dtype_df = inspector.get_data_types()
        print(dtype_df.to_string(index=False))
        
        print("\nDetailed info:")
        df.info()
        
        # Step 5: Missing Values
        print("\n" + "-"*70)
        print("STEP 5: MISSING VALUES ANALYSIS")
        print("-"*70)
        missing_report = inspector.get_missing_values_report()
        print(missing_report.to_string(index=False))
        
        if missing_report['Missing_Values'].sum() == 0 and missing_report['Empty_Strings'].sum() == 0:
            print("\n✓ No missing values or empty strings detected!")
        else:
            print(f"\n⚠ Found {missing_report['Missing_Values'].sum()} missing values")
        
        # Step 6: Sample of unique values
        print("\n" + "-"*70)
        print("STEP 6: UNIQUE VALUES PREVIEW (for context)")
        print("-"*70)
        print(f"Unique Train Numbers: {df['Train_No'].nunique()}")
        print(f"Sample Source Stations: {df['Source_Station_Name'].unique()[:5]}")
        print(f"Sample Destination Stations: {df['Destination_Station_Name'].unique()[:5]}")
        print(f"Unique Days: {df['days'].unique()}")
        
        # Step 7: Full Report
        print("\n" + "-"*70)
        print("STEP 7: COMPREHENSIVE INSPECTION REPORT")
        print("-"*70)
        report = inspector.generate_inspection_report()
        print(report)
        
        print("\n" + "="*70)
        print("TASK 1.1 COMPLETED SUCCESSFULLY")
        print("="*70)
        
        return df
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        print(f"\n❌ ERROR: Dataset not found at {RAW_DATA_PATH}")
        return None
    except Exception as e:
        logger.error(f"Task 1.1 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return None


if __name__ == "__main__":
    main()
