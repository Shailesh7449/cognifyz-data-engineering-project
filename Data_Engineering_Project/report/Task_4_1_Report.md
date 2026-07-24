# Task 4.1: Visualization

## Objective
- Create visualizations (bar charts, line charts, heatmaps) to represent various aspects (trains per station, day-wise distribution)
- Use Matplotlib, Seaborn, or Plotly
- Professional titles, labeled axes, readable colors, save PNG, publication-quality

---

## Code

**visualization.py - RailwayVisualizer class (7 standard + 4 additional):**
- `plot_day_distribution_bar()`: bar weekday blue #4C72B0 vs weekend orange #DD8452 value labels busiest annotation legend grid
- `plot_top_source_stations(top_n=15)`: horizontal bar viridis colormap value labels
- `plot_top_destination_stations()`: plasma colormap
- `plot_weekday_weekend_pie()`: pie shadow explode autopct white bold
- `plot_heatmap_source_day(top_n=10)`: heatmap 10x7 annotated YlGnBu linewidths
- `plot_train_type_distribution()`: two subplots bar train type + stacked bar train type by weekday/weekend
- `plot_correlation_trains_days()`: two subplots bar+trend+mean line and scatter day number vs count regression slope annotation Pearson r
- `create_additional_visualizations()` in task file:
  - line_chart_weekly_trend: line marker o fill_between mean dashed annotated yellow bbox
  - histogram_trains_per_source: bins 1,2,3,4,5-9,10-19,20-49,50-99,100+ viridis value labels annotation 183 single 11 100+
  - stacked_bar_weekday_weekend_top10: stacked bar top10 weekday vs weekend blue/orange
  - boxplot_trains_per_source: boxplot distribution trains per source patch blue median red annotations Q1 median Q3 Max CST-MUMBAI

**Task file:** `task_4_1_visualization.py` - 4 steps: load enriched, generate all standard 7, generate additional 4, inventory 11 charts + summary CSV

---

## Output

```
Standard 7 visualizations:
 day_distribution.png (199KB)
 top_15_source_stations.png (224KB)
 top_15_destination_stations.png (211KB)
 weekday_weekend_pie.png (214KB)
 heatmap_source_day_top10.png (324KB)
 train_type_distribution.png (223KB)
 correlation_trains_vs_days.png (366KB)

Additional 4:
 line_chart_weekly_trend.png (234KB)
 histogram_trains_per_source.png (197KB)
 stacked_bar_weekday_weekend_top10.png (255KB)
 boxplot_trains_per_source.png (154KB)

Total 11 charts in outputs/charts/ 2.6 MB total
  - boxplot_trains_per_source.png 154.7KB
  - correlation_trains_vs_days.png 366.6KB
  - day_distribution.png 199KB
  - heatmap_source_day_top10.png 324.5KB
  - histogram_trains_per_source.png 197.6KB
  - line_chart_weekly_trend.png 234.7KB
  - stacked_bar_weekday_weekend_top10.png 255.2KB
  - top_15_destination_stations.png 211.9KB
  - top_15_source_stations.png 224.6KB
  - train_type_distribution.png 223.3KB
  - weekday_weekend_pie.png 214KB

Visualization summary saved: visualization_summary.csv
 Chart_File Size_KB Type Description
 day_distribution.png 199 Other Day Distribution
 top_15_source_stations.png 224 Bar Top 15 Source Stations
 etc.

All charts 300 DPI publication-quality titles fontsize14 bold X/Y labels fontsize12 bold readable colors viridis plasma
```

---

## Explanation

**Chart Types Required vs Delivered:**
- Required: bar charts, line charts, heatmaps
- Delivered: 
  - Bar: day_distribution (bar), top source/dest (horizontal bar), histogram (bar), stacked bar
  - Line: line_chart_weekly_trend (line), correlation (line + scatter)
  - Heatmap: heatmap_source_day_top10
  - Plus: Pie (weekday/weekend), Box plot

**Professional Quality:**
- Titles 14 bold, labels 12 bold
- Readable colors viridis, plasma, blue/orange #4C72B0/#DD8452
- Value labels on bars, annotations busiest, mean lines, grid alpha 0.3
- Saved PNG 300 DPI bbox_inches tight facecolor white
- Suitable for stakeholder report

**Business Storytelling:**
- day_distribution: Shows Friday peak 1649 vs Monday 1503, Weekday vs Weekend colors immediate visual
- top source/dest: Shows hub concentration CST-MUMBAI dominates
- heatmap: Shows pattern per source per day, Thursday dip for HOWRAH visible color intensity
- weekday/weekend pie: 71.3% vs 28.7% immediate proportion
- correlation: Shows trend line slope + Pearson r low correlation no strong linear trend
- line_chart: Trend Mon->Sun increasing building to Friday
- histogram: Shows long tail 183 single-train stations, 11 100+ hubs
- stacked bar: Weekday vs Weekend composition per top source
- boxplot: Distribution trains per source median 4 Q1 2 Q3 11 Max 513 outlier CST-MUMBAI

**Deliverables:** 11 PNGs 300 DPI, visualization_summary.csv, report.

**Status:** ✅ COMPLETED

**Note:** Task 4.2 Reporting is Final_Internship_Report.md (comprehensive 500+ lines) which compiles all findings, visualizations, insights, recommendations, future scope suitable for stakeholders.
