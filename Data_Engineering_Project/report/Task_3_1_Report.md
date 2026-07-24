# Task 3.1: Pattern Analysis

## Objective
- Analyze the distribution of train journeys throughout the week. Visualize using bar plots or histograms.
- Identify patterns or trends in train operations based on source and destination stations.

---

## Code

**analysis.py:**
- `analyze_weekly_distribution()`: ordered counts, mean, std, max/min, slope, weekday/weekend avg, ratio
- `analyze_source_destination_patterns()`: top routes, bidirectional, hub balance

**visualization.py:**
- `plot_day_distribution_bar()`: bar with weekday blue vs weekend orange
- `plot_top_source_stations()`, `plot_top_destination_stations()`: horizontal bar viridis/plasma
- `plot_heatmap_source_day()`: heatmap 10x7 YlGnBu annotated
- `plot_weekday_weekend_pie()`: pie with shadow
- `plot_train_type_distribution()`

**Task file:** `task_3_1_pattern.py` - 9 steps: load enriched, weekly analysis, visualize day, source/dest patterns, visualize source/dest, weekday/weekend pie, train type, peak day per top source, save results.

---

## Output

```
Weekly Distribution:
 mean_daily 1587.57, std 53.52, max Friday 1649, min Monday 1503, range 146, CV 3.37%, slope 9.43 increasing, trend Increasing
 weekday_total 7918, weekend_total 3195, weekday_avg 1583.6, weekend_avg 1597.5, ratio 1.009

Ordered Day Counts:
 Monday 1503, Tuesday 1628, Wednesday 1612, Thursday 1526, Friday 1649, Saturday 1593, Sunday 1602

Top 10 Routes:
 TAMBARAM->CHENNAI BEACH 137, CHENNAI BEACH->TAMBARAM 137 (274 bidirectional total)
 CST-MUMBAI->PANVEL 94, PANVEL->CST-MUMBAI 93 (187 total)
 RAVLI JN->CST-MUMBAI 90, etc.

Top Bidirectional:
 (CHENNAI BEACH,TAMBARAM) 274, (CST-MUMBAI,PANVEL) 187, (CST-MUMBAI,RAVLI JN) 180, etc.

Hub Balance Top 10:
 TAMBARAM Out140 In140 Balance0 Total280, DELHI JN. Out88 In86 Balance-2 Total174, etc.

Visualizations saved:
 day_distribution.png (199KB), top_15_source_stations.png (224KB), top_15_destination_stations.png (211KB),
 heatmap_source_day_top10.png (324KB), weekday_weekend_pie.png (214KB), train_type_distribution.png (223KB)

Peak day per top source:
 CST-MUMBAI: Peak Saturday 80/513 (15.6%), SEALDAH peak Tuesday 65/372 (17.5%),
 CHENNAI BEACH peak Tuesday 58/339 (17.1%), HOWRAH peak Wednesday 60/338 (17.8%) + Thursday dip 28,
 KALYAN peak Saturday 48/285 (16.8%)

Pattern summary saved: pattern_analysis_summary.csv, weekly_distribution_detailed.csv
```

---

## Explanation

**Weekly Distribution:**
- Mean 1587.57, Std 53.5, CV 3.37% low variation balanced daily operations good asset utilization
- Friday busiest 1649, Monday quietest 1503, Range 146 = 9.2% mean, slope +9.43 increasing Mon->Sun
- Weekend avg 1597.5 > Weekday avg 1583.6 ratio 1.009 weekend slightly higher per day - leisure compensates business drop, daily service model maintained
- Ordered counts flat 1503-1649 indicates daily model

**Source/Destination Patterns:**
- Top routes all suburban shuttles (TAMBARAM-CHENNAI BEACH 274, CST-PANVEL 187) dominates train count but long-distance drives revenue - need segmentation
- Bidirectional top same: Chennai and Mumbai suburban loops
- Hub balance mostly 0 or -2 balanced inbound/outbound good rake utilization, small imbalances need balancing
- Peak day per source varies: CST Saturday, SEALDAH Tuesday, HOWRAH Wednesday with Thursday dip anomaly 28 vs 60 - hub-specific patterns need hub-specific timetabling not one-size-fits-all

**Visualizations:**
- day_distribution bar with weekday/weekend colors, value labels, busiest annotation
- top source/dest horizontal bar viridis/plasma
- heatmap 10x7 annotated YlGnBu shows intensity per source per day, Thursday dip visible for HOWRAH
- weekday/weekend pie 71.3% weekday
- train_type bar + stacked bar

**Business Insight:** Different hubs different peak days, not uniform, need hub-specific planning. Suburban dominates frequency. Low CV good utilization.

**Deliverables:** 6 charts, pattern CSVs, report.

**Status:** ✅ COMPLETED
