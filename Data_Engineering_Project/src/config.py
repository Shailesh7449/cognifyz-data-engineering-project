"""
Configuration file for Railway Data Engineering Project
Centralizes all paths and constants for maintainability
"""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
OUTPUTS_DIR = BASE_DIR / "outputs"
CHARTS_DIR = OUTPUTS_DIR / "charts"
REPORT_DIR = BASE_DIR / "report"
SRC_DIR = BASE_DIR / "src"

# File paths
RAW_DATA_PATH = DATASET_DIR / "Railway_info.csv"
CLEANED_DATA_PATH = OUTPUTS_DIR / "cleaned_data.csv"
ANALYSIS_RESULTS_PATH = OUTPUTS_DIR / "analysis_results.csv"

# Ensure directories exist
for directory in [DATASET_DIR, OUTPUTS_DIR, CHARTS_DIR, REPORT_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Data columns
EXPECTED_COLUMNS = [
    "Train_No",
    "Train_Name",
    "Source_Station_Name",
    "Destination_Station_Name",
    "days"
]

# Days of week ordering
DAYS_ORDER = [
    "Monday", "Tuesday", "Wednesday", 
    "Thursday", "Friday", "Saturday", "Sunday"
]

# Visualization settings
CHART_STYLE = "seaborn-v0_8-whitegrid"
COLOR_PALETTE = "viridis"
FIGURE_DPI = 300
FIGURE_SIZE = (12, 6)

# Logging
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
