<div align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas"/>
  <img src="https://img.shields.io/badge/Numpy-777BB4?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy"/>
  <img src="https://img.shields.io/badge/Matplotlib-11557c?style=for-the-badge&logo=python&logoColor=white" alt="Matplotlib"/>
  <img src="https://img.shields.io/badge/Seaborn-4C72B0?style=for-the-badge&logo=python&logoColor=white" alt="Seaborn"/>

  <h1>🚂 Railway Data Engineering Pipeline</h1>
  <p><strong>Professional End-to-End Data Engineering Lifecycle for Indian Railways Dataset</strong></p>
  <p><i>Cognifyz IT Solutions - Data Engineering Internship Project</i></p>
</div>

---

## 📋 Project Overview

This project implements a complete **Data Engineering lifecycle** for **11,113 Indian Railway train records**. It focuses on rigorous data cleaning, transformation, aggregation, and visualization to extract meaningful business insights from raw operational data.

Built with **production-quality standards**, this project demonstrates proficiency in Python, Pandas, ETL processes, and Data Analytics, making it an ideal portfolio piece for Data Engineering roles.

### 🌟 Key Highlights
- **Vectorized Data Processing:** Optimized data cleaning and transformations using Pandas and NumPy vectorization instead of slow `.apply()` loops.
- **Robust Exception Handling:** Comprehensive `try-except` blocks and professional logging for production-ready error resilience.
- **Object-Oriented Design:** Modular, reusable classes (`RailwayDataCleaner`, `RailwayVisualizer`) with strict typing.
- **Publication-Quality Visualizations:** 11 beautiful, high-resolution (300 DPI) charts for stakeholder reporting.
- **Data Quality:** Identified and resolved a systematic ETL bug affecting 10.37% of the dataset, ensuring a golden dataset with zero data loss.

---

## 📁 Project Architecture

```text
Data_Engineering_Project/
│
├── dataset/
│   └── Railway_info.csv              # Raw railway dataset (11,113 rows)
│
├── src/                              # Core ETL Modules
│   ├── config.py                     # Centralized paths & constants
│   ├── utils.py                      # Logging & helper utilities
│   ├── data_loader.py                # Data ingestion with exception handling
│   ├── data_inspector.py             # Data profiling and schema validation
│   ├── data_cleaning.py              # Missing value handling & vectorised standardization
│   ├── data_transformation.py        # Filtering, Grouping, & NumPy-based Enrichment
│   ├── analysis.py                   # Pattern recognition & Correlation analysis
│   └── visualization.py              # Publication-quality charts (Matplotlib/Seaborn)
│
├── outputs/                          # Generated Artifacts
│   ├── cleaned_data.csv              # Golden dataset
│   ├── enriched_data.csv             # Transformed dataset with derived columns
│   ├── analysis_results.csv          # Aggregated statistical results
│   └── charts/                       # 11 PNG visualizations (300 DPI)
│
├── report/                           # Markdown Reports
│   └── Final_Internship_Report.md    # Comprehensive stakeholder report
│
├── main.py                           # Master pipeline orchestrator
└── requirements.txt                  # Dependency tracking
```

---

## 🚀 Quick Start

### 1. Clone & Setup Environment
```bash
git clone <repo-url>
cd Data_Engineering_Project

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Execute the Pipeline
Run the master orchestrator to execute the entire ETL pipeline from end-to-end:
```bash
python main.py
```

---

## 📊 Dataset Intelligence

**Source**: `Railway_info.csv` | **Records**: 11,113 | **Columns**: 5

| Feature | Data Type | Description | Example |
|---------|-----------|-------------|---------|
| `Train_No` | `Int64` | Unique identifier for train service | `107`, `12952` |
| `Train_Name` | `String` | Operational name of the train | `MUMBAI RAJDH`, `PALACE ON WH` |
| `Source_Station_Name` | `String` | Originating station | `CST-MUMBAI`, `NEW DELHI` |
| `Destination_Station_Name` | `String` | Terminating station | `HOWRAH JN.`, `CHENNAI CENTRAL` |
| `days` | `String` | Scheduled operating day | `Monday`, `Saturday` |

### 🛠️ Data Quality Resolutions
- **Systematic ETL Bug Fix**: Fixed 1,153 rows (10.37%) with trailing 'd' artifacts (`Mondayd` -> `Monday`).
- **Whitespace Normalization**: Corrected 348 occurrences of double spaces in station and train names.
- **Case Standardization**: Enforced strict uppercase rules for robust `GROUP BY` aggregations.

---

## ✅ Project Execution Phases

### 🔹 Level 1: Data Ingestion & Quality Assurance
- **Inspection**: Initial data profiling, data type casting, and schema validation.
- **Statistics**: Analyzed unique stations, peak train frequencies, and network scale.
- **Cleaning**: Standardized string features using vectorized Pandas operations for optimal performance.

### 🔹 Level 2: Data Engineering & Feature Engineering
- **Filtering**: Segmented traffic for weekends and specific high-volume hubs.
- **Aggregation**: Grouped trains by source to identify critical infrastructure nodes.
- **Enrichment**: Used `np.select` to rapidly categorize trains by `Suburban` vs `Long_Distance` and determine `Weekday/Weekend` classifications.

### 🔹 Level 3: Advanced Analytics
- **Pattern Analysis**: Evaluated weekly traffic distribution and hub-specific peak days.
- **Correlation**: Conducted Pearson/Spearman correlations and Chi-square uniformity tests between operating days and train volume.

### 🔹 Level 4: Business Intelligence & Reporting
- **Visualization**: Generated comprehensive charts including heatmaps, stacked bars, and box plots.
- **Insights**: Drafted data-driven recommendations for scheduling, maintenance, and dynamic pricing.

---

## 📈 Executive Insights

- **Hub Concentration**: Top 1.2% of stations (11 hubs) handle **24%** of all originating traffic. CST-MUMBAI leads with 513 daily originations.
- **Weekly Operations**: Operations are highly balanced (CV=3.37%). Friday represents the peak (1,471 trains) and Monday the trough (1,342 trains), indicating a weekend-oriented travel surge.
- **Suburban Dominance**: Shuttles like `TAMBARAM <-> CHENNAI BEACH` (274 daily runs) dominate network frequency.

---

## 👨‍💻 Author

**Data Engineering Intern**  
*Cognifyz IT Solutions Internship*  

**Demonstrated Competencies**: Python, Pandas vectorization, ETL Pipelines, Data Cleansing, Exploratory Data Analysis, Data Visualization, Object-Oriented Programming, Git/GitHub Portfolio Construction.

---

## 📝 License

Released under the [MIT License](https://opensource.org/licenses/MIT). Suitable for portfolio, academic, and commercial use.
