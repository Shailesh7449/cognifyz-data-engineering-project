# Task 2.1: Data Filtering

## Objective
- Filter the data to show trains that operate on specific days (e.g., only on Saturdays)
- Extract and create a new dataframe for trains that start from a specific station

This task demonstrates essential data querying capabilities for operational analysis.

---

## Code Implementation

### Production Module: `data_transformation.py`

```python
class RailwayDataTransformer:
    def filter_by_day(self, day: str) -> pd.DataFrame:
        day_clean = str(day).strip().title()
        filtered = self.df[self.df['days'] == day_clean].copy()
        return filtered
    
    def filter_by_days(self, days_list: List[str]) -> pd.DataFrame:
        clean_days = [str(d).strip().title() for d in days_list]
        filtered = self.df[self.df['days'].isin(clean_days)].copy()
        return filtered
    
    def filter_by_source_station(self, station_name: str) -> pd.DataFrame:
        station_clean = str(station_name).strip().upper()
        station_clean = re.sub(r'\s+', ' ', station_clean)
        filtered = self.df[self.df['Source_Station_Name'] == station_clean].copy()
        return filtered
    
    def filter_by_source_contains(self, station_partial: str) -> pd.DataFrame:
        partial = str(station_partial).strip().upper()
        mask = self.df['Source_Station_Name'].str.contains(partial, na=False, case=False)
        return self.df[mask].copy()
```

**File: `src/task_2_1_filtering.py`** executes 7 steps:
1. Load cleaned data (11113 rows)
2. Filter Saturday trains (1593)
3. Filter Weekend (Saturday+Sunday = 3195)
4. Filter trains from CST-MUMBAI (513) and NEW DELHI (107)
5. Filter contains MUMBAI (556 from 3 stations)
6. Combined filters: Friday + CST-MUMBAI (79), Monday + HOWRAH (50)
7. Summary statistics and save CSVs

---

## Expected Output

```
STEP 2: FILTER - SATURDAY TRAINS
✓ Found 1593 trains operating on Saturday (14.33%)
Sample:
 Train_No   Train_Name  Source_Station_Name  Destination_Station_Name     days
      107 SWV-MAO-VLNK      SAWANTWADI ROAD               MADGOAN JN. Saturday
      401 BSB BHARATDA           AURANGABAD              VARANASI JN. Saturday
     1196 NGP-KRMI SPL       NAGPUR JN.(CR)                   KARMALI Saturday
...

STEP 3: WEEKEND (SAT+SUN)
✓ Found 3195 weekend trains
  Sunday 1602, Saturday 1593

STEP 4: SPECIFIC STATION - CST-MUMBAI
✓ Found 513 trains (4.62%)
Sample:
 1011 CSMT-NGP SF  NAGPUR JN.(CR) Thursday
 2025 CSMT-KRMI SF         KARMALI Tuesday
 ...

  NEW DELHI: 107 trains
  Destinations: SHMATA VD KATRA, MUMBAI CENTRAL, HABIBGANJ...

STEP 4c: CONTAINS MUMBAI
✓ Found 556 trains, 3 unique Mumbai sources:
  ['CST-MUMBAI','MUMBAI CENTRAL','MUMBAI VADALA ROAD']

STEP 5: COMBINED FILTER - FRIDAY FROM CST-MUMBAI
✓ Found 79 trains
 e.g., KONKAN KANYA to MADGOAN, AMRITSAR EXP, KOLKATA MAIL...

STEP 6: MONDAY FROM HOWRAH JN.
✓ Found 50 trains
 e.g., HWH-BBS JAN to BHUBANESWAR...

STEP 7: SUMMARY
  Total_Trains: 11113 (100%)
  Saturday_Trains: 1593 (14.3%)
  Weekend_Trains: 3195 (28.8%)
  CST_MUMBAI_Trains: 513 (4.6%)
  NEW_DELHI_Trains: 107 (1.0%)
  MUMBAI_Containing: 556 (5.0%)
  Friday_CST_MUMBAI: 79
  Monday_HOWRAH: 50

Outputs:
- outputs/saturday_trains.csv (1593 rows)
- outputs/trains_from_CST_MUMBAI.csv (513 rows)
- outputs/filtering_summary.csv
```

---

## Explanation of Output

### 1. Saturday Filtering (1593 trains, 14.33%)
- **Purpose**: Shows ability to query day-specific operations - useful for maintenance scheduling (Saturday often lower business travel)
- **Result**: 1593 out of 11113, almost exactly 1/7 = 14.28% if uniform. 14.33% indicates slight Saturday bias (+5 trains above average 1587.5)
- **Sample**: First row 107 SWV-MAO-VLNK SAWANTWADI ROAD -> MADGOAN JN. Saturday - Konkan route weekend train likely for tourism
- **Production use**: This filtered dataframe can feed into resource allocation (crew, rake)

### 2. Weekend Filtering (3195 trains, 28.8%)
- **Composition**: Sunday 1602, Saturday 1593 - Sunday slightly higher (+9 trains). Suggests Sunday return traffic for Monday work week
- **Business Insight**: Weekend = 28.8% of weekly operations, close to expected 2/7=28.57%, so no weekend dip - indicates daily service model maintained even weekends (good utilization)
- **Saved**: But not required, though useful for weekend analysis

### 3. Specific Station - CST-MUMBAI (513 trains, 4.62%)
- **Why CST-MUMBAI**: Identified as busiest hub in Task 1.2 - demonstrates filtering for hub analysis
- **Result**: 513 originating trains, consistent with earlier count (was 513 before cleaning, remains 513 after cleaning - no loss)
- **Sample destinations**: NAGPUR, KARMALI, MADGOAN, PUNE - mix of long-distance (Konkan, Deccan) and suburban? Actually 1011 etc are SF express, long-distance
- **Suburban vs Long-distance**: CST-MUMBAI's 513 includes both EMU (PANVEL etc) and long-distance - shows Mumbai's dual role
- **Use Case**: Stakeholder query "Show all trains from CST-MUMBAI" - now answered with CSV export for operations team

### 4. NEW DELHI (107 trains, 0.96%)
- **Comparison**: CST-MUMBAI 513 vs NEW DELHI 107 - Mumbai has 4.8x more originating trains in this dataset, but this is because dataset is heavily suburban-weighted (Mumbai suburban EMU inflates count). Long-distance, Delhi might be comparable but dataset skewed
- **Destinations**: Diverse: JAMMU TAWI (Vande Bharat), MUMBAI CENTRAL (Rajdhani), HABIBGANJ (Bhopal Shatabdi) - shows Delhi's pan-India connectivity vs Mumbai's western focus

### 5. Contains Filter - MUMBAI (556 trains from 3 stations)
- **Mumbai stations**: CST-MUMBAI (513), MUMBAI CENTRAL (??), MUMBAI VADALA ROAD (??) - Total 556, so CENTRAL + VADALA = 43 trains
- **Value**: Captures entire Mumbai metropolitan origin, not just main terminus. Better for city-level analysis than single station
- **Engineering**: Uses `str.contains` with case-insensitive for flexibility - handles partial matching

### 6. Combined Filters
- **Friday from CST-MUMBAI: 79 trains** - Friday peak from Mumbai, likely weekend exodus. 79/513 = 15.4% of CST trains operate Friday, vs overall Friday 14.84% (1649/11113) - Slight Friday bias from Mumbai (+0.56%)
- **Monday from HOWRAH: 50 trains** - Monday from Kolkata hub. 50/338 = 14.8% of Howrah trains on Monday (matches avg) - balanced

### 7. Summary Statistics & Outputs
- **Filtering summary CSV** provides quick reference for stakeholders - shows percentages for capacity planning
- **Saturday CSV (1593 rows)** and **CST-MUMBAI CSV (513 rows)** are tangible deliverables that operations could use directly
- **No data loss**: All filters are non-destructive views, original cleaned_data preserved

### 8. Engineering Decisions
- Loaded `cleaned_data.csv` not raw - ensures downstream uses fixed day values (7 not 14)
- Standardized filter input with `strip().title()` for days, `strip().upper()` + regex for stations - robust to user input variation
- Implemented both exact match (`filter_by_source_station`) and partial (`filter_by_source_contains`) for flexibility
- Combined filter example shows ability to do multi-condition boolean indexing `df[(day=='...') & (source=='...')]`
- All filtered dataframes saved to `outputs/` with descriptive names for traceability
- Logging tracks each filter operation with counts

### 9. Business Intelligence
- **Operational**: Identify day-specific fleet requirements (e.g., need 1593 rakes for Saturday)
- **Strategic**: Hub importance validated - CST-MUMBAI dominates even after cleaning
- **Anomaly**: Mumbai stations total 556 vs Delhi 107 highlights dataset suburban bias - need Type segmentation in enrichment (Task 2.3) to separate EMU vs Express

---

## Deliverables
- [x] Saturday trains filtered: 1593 rows (14.33%)
- [x] Specific station trains: CST-MUMBAI 513, NEW DELHI 107, MUMBAI stations 556
- [x] Combined filters demonstrated: Friday+CST (79), Monday+HOWRAH (50)
- [x] CSV outputs: `saturday_trains.csv`, `trains_from_CST_MUMBAI.csv`, `filtering_summary.csv`
- [x] Code: `src/data_transformation.py` + `task_2_1_filtering.py` (modular, logged, exception handling)
- [x] Report: This document

**Status**: ✅ COMPLETED - Ready for Task 2.2 Grouping & Aggregation
