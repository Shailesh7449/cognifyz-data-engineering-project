# Task 3.2: Correlation and Insights

## Objective
- Explore if there is any correlation between the number of trains and specific days
- Provide insights and recommendations

---

## Code

**analysis.py:**
- `correlation_trains_vs_days()`: Pearson, Spearman, mean, std, CV, chi-square uniformity, chi-square top source, autocorr lag-1
- `generate_insights_and_recommendations()`: 7 insights + 7 recommendations based on weekly, corr, patterns

**Visualization:**
- `plot_correlation_trains_days()`: Two subplots bar+trend+mean line and scatter day number vs count with regression slope, annotation Pearson r

**Task:** `task_3_2_correlation.py` - 7 steps: load, correlation, visualize correlation, generate insights, additional correlation train type vs weekday/weekend chi-square, hub size vs weekend ratio, save results

---

## Output

```
Correlation Results:
 Pearson r (day number vs count) 0.3806 low-moderate positive weak increasing
 Spearman 0.1786 p=0.7017 not significant rank correlation
 Mean 1587.57, Std 49.55, CV 3.12%
 Chi-square uniformity 10.83 vs critical 12.59 (df=6 alpha0.05) - uniform distribution
 Chi-square top source CST-MUMBAI 5.01 uniform for CST
 Autocorr lag-1 -0.58 negative autocorrelation
 Train counts per day: Mon1503 Tue1628 Wed1612 Thu1526 Fri1649 Sat1593 Sun1602

Pearson 0.3806, Spearman 0.1786 p=0.7017, Chi2 10.83 uniform, Interpretation uniform + no strong linear trend

Visualization: correlation_trains_vs_days.png (366KB) - bar with trend + scatter with regression slope 9.4

Key Insights (7):
1. Busiest Friday 1649 quietest Monday 1503 diff 146 9.2% mean
2. Low variation CV=3.4% balanced daily operations good utilization
3. Weekend avg 1597.5 vs Weekday avg 1583.6 ratio 1.01 weekend almost equal weekday daily service model
4. Weekly trend Increasing slope 9.4
5. Low Pearson 0.381 no strong linear trend
6. Chi-square 10.83 uniform
7. Top route TAMBARAM->CHENNAI BEACH 137 suburban shuttle dominates

Recommendations (7):
1. Monday quietest - schedule preventive maintenance Mondays
2. Friday busiest 1649 - ensure full crew/rake Fridays
3. Load balancing Range 146 - dynamic pricing Monday promo
4. Suburban vs Long-distance segmentation needed 24% identified but true >50% due to PL1 naming - build improved classifier
5. Top 11 stations handle 24% traffic - prioritize infrastructure upgrades
6. 206 stations operate only 1 day/week weekly specials - evaluate upgrade to bi/tri-weekly
7. 206 stations single train - assess viability vs social obligation

Additional Correlation:
 Train Type vs Day Category row % Weekday/Weekend: Long 70.9/29.1 Other 71.5/28.5 Suburban 70.7/29.3 uniform
 Chi2 Train Type vs Day Category: Chi2=0.68 p=0.7119 dof=2 not significant independent

 Hub size vs weekend ratio correlation -0.006 low correlation big hubs don't have different weekend preference than small hubs
 Top 10 hubs weekend ratio: CST 0.29 SEALDAH 0.27 CHENNAI BEACH 0.28 HOWRAH 0.29 KALYAN 0.33 outlier

Saved: correlation_analysis.csv, insights_and_recommendations.txt
```

---

## Explanation

**Correlation Trains vs Days:**
- Day numbers 1-7 vs counts: Pearson 0.38 low-moderate weak increasing Mon->Sun, Spearman 0.17 even weaker rank, p=0.70 not significant no strong monotonic trend
- Chi-square 10.83 <12.59 critical fails to reject uniform null - statistically uniform distribution not significantly non-uniform vs equal 1/7 each day 1587 each - variation 1503-1649 within random fluctuation, not systematic bias, despite Friday max Monday min operationally matters
- Mean 1587.57 std 49.55 CV 3.12% low
- Autocorr lag-1 -0.58 negative high day followed by low? With n=7 not robust
- Train counts per day flat 1503-1649

**Additional Correlations:**
- Train Type vs Day Category chi-square p=0.71 no association - train type independent weekday/weekend weekend service equally maintained across types not just long-distance cut
- Hub size vs weekend ratio corr -0.006 no correlation - big hubs don't have different weekend behavior than small except Kalyan 33.3% outlier more weekend leisure

**Insights & Recommendations:**
- Low variation CV 3.4% balanced good utilization
- Weekend avg slightly higher than weekday avg ratio 1.01 daily service model
- Increasing slope 9.4
- Low Pearson no strong linear trend
- Uniform chi-square
- Top route suburban shuttle dominates
- Recommendations: Monday maintenance, Friday full crew, dynamic pricing Monday, segmentation, hub upgrades, weekly upgrade, single train viability

**Business Impact:** Statistical uniformity means daily counts not significantly different from equal, but operationally Friday peak still needs crew. Insights provide actionable resource planning.

**Deliverables:** correlation_analysis.csv, insights txt, correlation chart, report.

**Status:** ✅ COMPLETED
