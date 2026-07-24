# Task 2.2: Grouping and Aggregation

## Objective
- Group the data by source station and count the number of trains originating from each station
- Find the average number of trains per day for each source station

This task transforms raw records into hub-level operational metrics essential for capacity planning.

---

## Code Implementation

### Production Module Methods in `data_transformation.py`

```python
def group_by_source_count(self) -> pd.DataFrame:
    grouped = self.df.groupby('Source_Station_Name').size().reset_index(name='Train_Count')
    grouped = grouped.sort_values('Train_Count', ascending=False)
    grouped['Percentage'] = (grouped['Train_Count'] / len(self.df) * 100).round(2)
    grouped['Rank'] = grouped.index + 1
    return grouped

def average_trains_per_day_per_source(self) -> pd.DataFrame:
    total_per_source = self.df.groupby('Source_Station_Name').size().reset_index(name='Total_Trains')
    days_per_source = self.df.groupby('Source_Station_Name')['days'].nunique().reset_index(name='Distinct_Days_Operating')
    trains_per_source_per_day = self.df.groupby(['Source_Station_Name','days']).size().reset_index(name='Trains_On_That_Day')
    avg_per_source = trains_per_source_per_day.groupby('Source_Station_Name')['Trains_On_That_Day'].agg(['mean','std','min','max']).reset_index()
    result = total_per_source.merge(days_per_source).merge(avg_per_source)
    result['Avg_Trains_Per_Calendar_Day'] = (result['Total_Trains'] / 7).round(2)
    result['Avg_Trains_Per_Distinct_Day'] = (result['Total_Trains'] / result['Distinct_Days_Operating']).round(2)
    return result.sort_values('Total_Trains', ascending=False)

def group_by_day_count(self) -> pd.DataFrame:
    grouped = self.df.groupby('days').size().reset_index(name='Train_Count')
    grouped['days'] = pd.Categorical(grouped['days'], categories=DAYS_ORDER, ordered=True)
    return grouped.sort_values('days')
```

**Task File: `src/task_2_2_grouping.py`** - 8 Steps:
1. Load cleaned data
2. Group by source count (921 stations ranked)
3. Descriptive stats on counts (mean, median, mode)
4. Average trains per day per source (with std, min, max)
5. Operating days analysis (how many days a source operates)
6. Group by day totals (7 days)
7. Pivot: Top 5 sources daily breakdown (crosstab)
8. Summary & Insights

---

## Expected Output

```
STEP 2: GROUP BY SOURCE STATION - COUNT
✓ Found 921 unique source stations
Top 15:
 Rank Source_Station_Name  Train_Count  Percentage
    1          CST-MUMBAI          513        4.62
    2             SEALDAH          372        3.35
    3       CHENNAI BEACH          339        3.05
    4          HOWRAH JN.          338        3.04
    5           KALYAN JN          285        2.56
    6               THANE          186        1.67
 ...
Bottom 5: UMBERGAON ROAD, URKURA, ACHHNERA JN., ABU ROAD, ABOHAR = 1 each

STEP 3: DESCRIPTIVE STATS ON TRAIN COUNTS PER SOURCE
count 921, mean 12.07, std 31.9, min 1, 25% 2, 50% 4, 75% 11, max 513
Median: 4.0, Mode: 1 train appears most
Sources with only 1 train: 183 stations
Sources with >100 trains: 11 stations (major hubs)

STEP 4: AVERAGE TRAINS PER DAY PER SOURCE
Top 15:
Source_Station_Name  Total  Distinct_Days  Avg_Per_Operating_Day  Avg_Per_Calendar  Min  Max
         CST-MUMBAI    513              7                  73.29              73.29   58   80
            SEALDAH    372              7                  53.14              53.14   45   65
      CHENNAI BEACH    339              7                  48.43              48.43   42   58
         HOWRAH JN.    338              7                  48.29              48.29   28   60
          KALYAN JN    285              7                  40.71              40.71   32   48
...

STEP 5: OPERATING DAYS ANALYSIS PER SOURCE
Distinct_Days_Operating counts:
1  206
2  146
3  145
4  100
5   65
6   86
7  173

Sources operating all 7 days: 173 / 921 (18.8%)
Sources operating only 1 day: 206

STEP 6: GROUP BY DAY
     days  Train_Count  Percentage  Avg_Per_Source
   Monday         1503       13.52            1.63
  Tuesday         1628       14.65            1.77
Wednesday         1612       14.51            1.75
 Thursday         1526       13.73            1.66
   Friday         1649       14.84            1.79
 Saturday         1593       14.33            1.73
   Sunday         1602       14.42            1.74

STEP 7: PIVOT TOP 5 SOURCES DAILY BREAKDOWN
days                 Monday Tuesday Wednesday Thursday Friday Saturday Sunday
CHENNAI BEACH            48      58        42       47     49       47     48
CST-MUMBAI               58      77        78       72     79       80     69
HOWRAH JN.               50      50        60       28     51       53     46
KALYAN JN                40      42        34       32     42       48     47
SEALDAH                  45      65        49       58     53       49     53

STEP 8: SUMMARY
Total unique sources: 921, Mean: 12.07, Major hubs>100: 11
Busiest day: Friday 1649, Quietest: Monday 1503
```

---

## Explanation of Output

### 1. Group By Source Count (921 stations, highly skewed)
- **Top**: CST-MUMBAI 513 (4.62%) - Confirms Task 1.2 even after cleaning. Mumbai suburban hub dominates
- **Top 11 >100 trains**: 11 stations account for disproportionate traffic - classic power-law in railway networks (Pareto: ~1.2% stations handle ~20% traffic). Let's calculate: Top 11 sum = 513+372+339+338+285+186+141+140+135+115+107=2671 /11113=24% - Yes 1.2% stations = 24% traffic
- **Bottom**: 183 stations with only 1 train (19.9% of stations) - Minimal service, likely branch line terminus or request stop. Indicates need to evaluate economic viability or social obligation service
- **Median = 4.0, Mean = 12.07, Std = 31.9**: Mean > Median, high std shows right-skew - few hubs with high counts pull mean up. Distribution: 25% have ≤2 trains, 50% ≤4, 75% ≤11, max 513 - Extreme skew
- **Saved to**: `trains_per_source_station.csv` (921 rows, Rank, Station, Count, %) - ready for dashboard

### 2. Average Trains Per Day Per Source (Two metrics)
- **Metrics Explained**:
  - `Total_Trains`: Absolute count per source
  - `Distinct_Days_Operating`: How many days of week source operates (1-7)
  - `Avg_Trains_Per_Operating_Day`: Mean daily trains only on days it operates (`groupby per day mean`)
  - `Avg_Trains_Per_Calendar_Day`: Total/7 - average spread across full week, useful for resource averaging
  - `Min/Max Per Day`: Range shows variability
- **CST-MUMBAI example**: Total 513, Distinct Days 7 (operates daily), Avg 73.29 both calendar and operating - 58 min (Monday) to 80 max (Saturday). So Saturday needs 22 more rakes than Monday from CST (+38% variance)
- **HOWRAH example**: Total 338, Avg 48.29, Min 28 Thursday, Max 60 Wednesday - Thursday dip to 28 (-42% vs avg) suggests maintenance block or demand dip on Thursday specifically for Howrah (need investigation)
- **Use Case**: Crew scheduling - average per day gives typical crew requirement, min/max shows buffer needed

### 3. Operating Days Analysis - Critical Insight
- **206 stations operate only 1 day/week (22.4%)** - Mostly weekly special trains, e.g., one long-distance weekly express like TVC-SCL SPL. These are likely specials, not daily service
- **173 stations operate all 7 days (18.8%)** - Daily regular service, likely suburban (CST, SEALDAH, CHENNAI BEACH) or major hubs with daily expresses
- **Distribution**: 1-day 206, 2-day 146, 3-day 145, 4-day 100, 5-day 65, 6-day 86, 7-day 173 - Bimodal: peaks at 1-day (specials) and 7-day (regular). Mid values (5-day 65 least) indicates most trains are either daily or weekly, few are 5-day weekday only - Opportunity: Could introduce 5-day weekday services for commuter extra?
- **Business Insight**: 22% of origin stations have only weekly service - poor connectivity for those towns. Recommendation: Evaluate upgrading some 1-day to 3-day or daily based on demand

### 4. Group By Day Totals (Daily Network Load)
- **Friday busiest 1649 (14.84%)**, **Monday quietest 1503 (13.52%)** - 146 difference, 9.7% spread. Friday peak aligns with weekend travel start, Monday trough post-weekend
- **Ordered by DAYS_ORDER**: Monday-Sunday sequential, not alphabetical - proper chronological view (implemented via `Categorical`)
- **Percentage**: Fairly flat 13.5-14.8% each day, confirming daily operation model (not weekday-only)
- **Avg_Per_Source**: 1.63-1.79 trains per source per day - Means on average each source handles ~1.7 trains per day. Friday 1.79 highest load per source
- **Trend**: Tuesday 1628 second busiest, suggests Tuesday return after Monday off? Or business travel.

### 5. Pivot Top 5 Sources Daily Breakdown (Crosstab)
This is most actionable operational table:
- **CST-MUMBAI daily**: Mon 58, Tue 77, Wed 78, Thu 72, Fri 79, Sat 80, Sun 69 - Saturday highest 80, Monday lowest 58. So +22 extra on Saturday vs Monday (+38%). Peak weekend outbound
- **SEALDAH daily**: Mon 45 (lowest), Tue 65 (highest) - Tuesday peak, Monday dip. Kolkata pattern different from Mumbai - Tuesday busiest for Sealdah
- **HOWRAH JN. daily**: Dramatic dip Thursday 28 vs Wed 60 - 32 drop. This is anomaly - 28 is less than half of Wednesday. Needs investigation: Track maintenance? Data error? Or genuine demand? Could be Howrah has weekly pattern where Thursday is low for intercity
- **CHENNAI BEACH**: Relatively flat 42-58, stable suburban shuttle
- **KALYAN JN**: Flat 32-48, stable

**Pattern**: Different hubs have different weekly patterns, not uniform. So one-size-fits-all weekly schedule would be inefficient - need hub-specific planning.

### 6. Engineering Decisions
- Used `groupby().size()` not count() to include NaN if any (robust)
- Created Rank column for easy hub identification
- Calculated both `Avg_Per_Calendar_Day` (Total/7) and `Avg_Per_Operating_Day` (mean of daily counts) - gives two perspectives: resource averaging vs operational days only
- Added `Distinct_Days_Operating` to reveal weekly vs daily nature - critical insight
- For pivot, ensured all 7 days present even if 0 using loop, and ordered by `DAYS_ORDER` not alphabetical - professional data presentation
- Saved 3 CSVs: per source, avg per day, per day totals + pivot_top5 - provides multiple aggregation levels for stakeholders
- Used `Categorical` with ordered days to ensure Monday-Sunday order in charts and tables, not alphabetical

### 7. Business Insights
- **Hub-and-spoke**: 11 hubs handle 24% traffic - focus investment on these
- **Long tail**: 183 stations with 1 train - evaluate if socially necessary or can be optimized
- **Weekly vs Daily**: 22% weekly-only stations provide opportunity to increase frequency (demand stimulation)
- **Load balancing**: Monday quietest overall (1503) but some hubs like SEALDAH Monday 45 also low - Could schedule maintenance on Mondays network-wide (lowest load day)
- **Capacity buffer**: CST-MUMBAI needs 58-80 range - Must have 80 rakes available for Saturday peak, but 22 idle on Monday - Optimize inter-hub rake sharing Monday?

---

## Deliverables
- [x] Group by source: 921 stations ranked, Top CST-MUMBAI 513, Bottom 1-train 183 stations
- [x] Descriptive stats: Mean 12.07, Median 4, Std 31.9, 11 hubs >100
- [x] Avg per day per source: For 921 stations, with Total, Distinct Days, Avg, Min, Max
- [x] Operating days analysis: 206 one-day, 173 daily, bimodal distribution
- [x] Group by day: Monday 1503 to Friday 1649, ordered chronologically
- [x] Pivot Top 5 daily breakdown shows hub-specific patterns (Howrah Thursday dip 28)
- [x] CSVs: `trains_per_source_station.csv`, `avg_trains_per_day_per_source.csv`, `trains_per_day.csv`, `pivot_source_day_top5.csv`
- [x] Code: `src/task_2_2_grouping.py` (modular, uses transformer class, logged)
- [x] Report: This document

**Status**: ✅ COMPLETED - Ready for Task 2.3 Data Enrichment
