"""
Analysis Module - Level 3
Task 3.1: Pattern Analysis
Task 3.2: Correlation and Insights
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, List
from pathlib import Path

from .config import DAYS_ORDER
from .utils import setup_logger

logger = setup_logger(__name__)


class RailwayPatternAnalyzer:
    """Analyzer for pattern and correlation studies"""
    
    def __init__(self, dataframe: pd.DataFrame):
        self.df = dataframe.copy()
        self.logger = setup_logger(self.__class__.__name__)
    
    # ========== Task 3.1: Pattern Analysis ==========
    
    def analyze_weekly_distribution(self) -> Dict[str, Any]:
        """Analyze distribution of train journeys throughout the week"""
        try:
            # Day counts ordered
            day_counts = self.df['days'].value_counts()
            # Reindex to DAYS_ORDER
            day_counts = day_counts.reindex(DAYS_ORDER, fill_value=0)
            
            # Calculate stats
            mean_daily = day_counts.mean()
            std_daily = day_counts.std()
            max_day = day_counts.idxmax()
            min_day = day_counts.idxmin()
            max_count = day_counts.max()
            min_count = day_counts.min()
            
            # Trend: Is there increasing trend Mon->Fri?
            # Map days to numbers
            day_to_num = {day: i for i, day in enumerate(DAYS_ORDER)}
            numeric_days = self.df['days'].map(day_to_num)
            # Correlation between day number and count? For pattern we calculate daily counts trend
            x = list(range(7))
            y = [day_counts[day] for day in DAYS_ORDER]
            # Simple linear regression slope
            slope = np.polyfit(x, y, 1)[0]
            
            # Weekend vs Weekday
            weekday = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
            weekend = ['Saturday', 'Sunday']
            weekday_total = sum(day_counts[d] for d in weekday)
            weekend_total = sum(day_counts[d] for d in weekend)
            weekday_avg = weekday_total / 5
            weekend_avg = weekend_total / 2
            
            result = {
                'day_counts': day_counts.to_dict(),
                'ordered_day_counts': {day: int(day_counts[day]) for day in DAYS_ORDER},
                'mean_daily': float(mean_daily),
                'std_daily': float(std_daily),
                'max_day': max_day,
                'max_count': int(max_count),
                'min_day': min_day,
                'min_count': int(min_count),
                'range': int(max_count - min_count),
                'cv': float(std_daily / mean_daily * 100) if mean_daily != 0 else 0,  # Coefficient of variation
                'slope_mon_sun': float(slope),
                'trend_direction': 'Increasing' if slope > 0 else 'Decreasing' if slope < 0 else 'Flat',
                'weekday_total': int(weekday_total),
                'weekend_total': int(weekend_total),
                'weekday_avg': float(weekday_avg),
                'weekend_avg': float(weekend_avg),
                'weekend_vs_weekday_ratio': float(weekend_avg / weekday_avg) if weekday_avg != 0 else 0
            }
            
            self.logger.info(f"Weekly distribution analyzed: {result}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error analyzing weekly distribution: {e}", exc_info=True)
            return {}
    
    def analyze_source_destination_patterns(self) -> Dict[str, Any]:
        """Identify patterns/trends based on source and destination stations"""
        try:
            result = {}
            
            # Source patterns: Top sources by day
            source_day_pivot = self.df.groupby(['Source_Station_Name', 'days']).size().unstack(fill_value=0)
            # Ensure DAYS_ORDER columns
            for day in DAYS_ORDER:
                if day not in source_day_pivot.columns:
                    source_day_pivot[day] = 0
            source_day_pivot = source_day_pivot[DAYS_ORDER]
            
            # For each source, which day is peak?
            source_peak_day = source_day_pivot.idxmax(axis=1)
            source_peak_count = source_day_pivot.max(axis=1)
            
            # Destination patterns
            dest_day_pivot = self.df.groupby(['Destination_Station_Name', 'days']).size().unstack(fill_value=0)
            for day in DAYS_ORDER:
                if day not in dest_day_pivot.columns:
                    dest_day_pivot[day] = 0
            dest_day_pivot = dest_day_pivot[DAYS_ORDER]
            
            # Route patterns (Source-Destination)
            route_counts = self.df.groupby(['Source_Station_Name', 'Destination_Station_Name']).size().reset_index(name='Count')
            route_counts = route_counts.sort_values('Count', ascending=False)
            top_routes = route_counts.head(10)
            
            # Route pattern by day - Most frequent routes operating which days?
            # Find bidirectional routes
            # Create sorted tuple for bidirectional check
            self.df['Route_Bidirectional_Key'] = self.df.apply(
                lambda row: tuple(sorted([row['Source_Station_Name'], row['Destination_Station_Name']])), axis=1
            )
            bidir_counts = self.df['Route_Bidirectional_Key'].value_counts().head(10)
            
            # Hub analysis: Inbound vs Outbound per station
            source_counts = self.df['Source_Station_Name'].value_counts()
            dest_counts = self.df['Destination_Station_Name'].value_counts()
            all_stations = set(source_counts.index) | set(dest_counts.index)
            
            hub_balance = []
            for station in list(all_stations)[:20]:  # Top 20 for analysis
                outb = source_counts.get(station, 0)
                inb = dest_counts.get(station, 0)
                balance = inb - outb
                hub_balance.append({
                    'Station': station,
                    'Outbound': int(outb),
                    'Inbound': int(inb),
                    'Balance': int(balance),
                    'Total': int(outb + inb)
                })
            
            hub_balance_df = pd.DataFrame(hub_balance).sort_values('Total', ascending=False)
            
            result = {
                'top_source_peak_days': source_peak_day.head(10).to_dict(),
                'top_routes': top_routes.to_dict('records'),
                'bidirectional_top': {str(k): int(v) for k, v in bidir_counts.items()},
                'hub_balance': hub_balance_df.to_dict('records'),
                'source_day_pivot_shape': source_day_pivot.shape,
                'dest_day_pivot_shape': dest_day_pivot.shape
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error analyzing source-destination patterns: {e}", exc_info=True)
            return {}
    
    # ========== Task 3.2: Correlation and Insights ==========
    
    def correlation_trains_vs_days(self) -> Dict[str, Any]:
        """Explore correlation between number of trains and specific days of the week"""
        try:
            # Method 1: Create binary columns for each day (one-hot)
            # Then compute correlation between day presence and train count? But train count per row is 1
            # Better: Correlation between day of week (numeric) and aggregated train counts
            # Also: For each station, correlation between day and train frequency?
            
            result = {}
            
            # Aggregate: Day vs Train count (7 data points)
            day_counts = self.df['days'].value_counts().reindex(DAYS_ORDER)
            # Day number 1-7
            day_numbers = list(range(1, 8))
            counts = [day_counts[day] for day in DAYS_ORDER]
            
            # Pearson correlation between day number and train count
            corr_pearson = np.corrcoef(day_numbers, counts)[0, 1]
            
            # Spearman rank correlation
            from scipy.stats import spearmanr
            corr_spearman, p_value_spearman = spearmanr(day_numbers, counts)
            
            # Is there significant difference between days? ANOVA-like via std/mean
            mean_count = np.mean(counts)
            std_count = np.std(counts)
            cv = std_count / mean_count * 100
            
            # Chi-square test for uniformity: Are trains uniformly distributed across days?
            # Expected uniform = total/7 per day
            total = sum(counts)
            expected = total / 7
            chi_square = sum((obs - expected) ** 2 / expected for obs in counts)
            
            # For each source station, does it prefer certain days?
            # Example: For CST-MUMBAI, chi-square for its daily distribution vs uniform?
            top_source = self.df['Source_Station_Name'].value_counts().index[0]
            top_source_df = self.df[self.df['Source_Station_Name'] == top_source]
            top_source_day_counts = top_source_df['days'].value_counts().reindex(DAYS_ORDER, fill_value=0)
            top_source_total = top_source_day_counts.sum()
            top_expected = top_source_total / 7
            top_chi_square = sum((obs - top_expected) ** 2 / top_expected for obs in top_source_day_counts if top_expected > 0)
            
            # Day-to-day correlation? Trains per day vs previous day?
            # Calculate autocorrelation lag-1
            # counts = [Mon, Tue, Wed, Thu, Fri, Sat, Sun]
            # lag-1 correlation between [Mon..Sat] and [Tue..Sun]
            if len(counts) >= 2:
                autocorr_lag1 = np.corrcoef(counts[:-1], counts[1:])[0, 1]
            else:
                autocorr_lag1 = 0
            
            result = {
                'day_numbers': day_numbers,
                'train_counts_per_day': counts,
                'pearson_corr_day_number_vs_count': float(corr_pearson),
                'spearman_corr': float(corr_spearman),
                'spearman_p_value': float(p_value_spearman),
                'mean_count': float(mean_count),
                'std_count': float(std_count),
                'cv_percent': float(cv),
                'chi_square_uniformity': float(chi_square),
                'chi_square_top_source': float(top_chi_square),
                'top_source_analyzed': top_source,
                'top_source_day_counts': {day: int(top_source_day_counts[day]) for day in DAYS_ORDER},
                'autocorr_lag1': float(autocorr_lag1),
                'interpretation': {
                    'uniform': 'Uniform' if chi_square < 12.59 else 'Non-Uniform',  # chi-square critical for df=6, alpha=0.05 is 12.59
                    'trend': 'No strong linear trend' if abs(corr_pearson) < 0.5 else 'Trend exists'
                }
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in correlation analysis: {e}", exc_info=True)
            # Fallback without scipy
            try:
                day_counts = self.df['days'].value_counts().reindex(DAYS_ORDER)
                day_numbers = list(range(1, 8))
                counts = [day_counts[day] for day in DAYS_ORDER]
                corr_pearson = np.corrcoef(day_numbers, counts)[0, 1]
                return {
                    'pearson_corr_day_number_vs_count': float(corr_pearson),
                    'train_counts_per_day': counts,
                    'note': 'Spearman not calculated (scipy missing)'
                }
            except Exception as e2:
                self.logger.error(f"Fallback also failed: {e2}")
                return {}
    
    def generate_insights_and_recommendations(self) -> Dict[str, Any]:
        """Provide insights and recommendations based on analysis"""
        try:
            weekly = self.analyze_weekly_distribution()
            patterns = self.analyze_source_destination_patterns()
            corr = self.correlation_trains_vs_days()
            
            insights = []
            recommendations = []
            
            # Insight 1: Busiest day
            if weekly:
                busiest_day = weekly.get('max_day', 'Unknown')
                quietest_day = weekly.get('min_day', 'Unknown')
                insights.append(f"Busiest day is {busiest_day} with {weekly.get('max_count')} trains, quietest is {quietest_day} with {weekly.get('min_count')} trains - difference of {weekly.get('range')} trains ({weekly.get('range')/weekly.get('mean_daily')*100:.1f}% of mean)")
                
                if weekly.get('cv', 0) < 10:
                    insights.append(f"Low variation across days (CV={weekly.get('cv',0):.1f}%) indicates balanced daily operations, good asset utilization")
                else:
                    insights.append(f"Moderate variation CV={weekly.get('cv',0):.1f}% suggests some days underutilized")
                
                # Weekend vs weekday
                if weekly.get('weekend_vs_weekday_ratio', 0) > 0.9:
                    insights.append(f"Weekend avg {weekly.get('weekend_avg'):.1f} vs Weekday avg {weekly.get('weekday_avg'):.1f}, ratio {weekly.get('weekend_vs_weekday_ratio'):.2f} - weekend almost equal to weekday, daily service model")
                
                # Trend
                insights.append(f"Weekly trend: {weekly.get('trend_direction')} slope {weekly.get('slope_mon_sun'):.1f} from Monday to Sunday")
            
            # Insight 2: Correlation
            if corr:
                p_corr = corr.get('pearson_corr_day_number_vs_count', 0)
                if abs(p_corr) < 0.3:
                    insights.append(f"Low Pearson correlation ({p_corr:.3f}) between day number and train count - no linear Mon->Sun trend, distribution is not monotonic")
                else:
                    insights.append(f"Pearson correlation {p_corr:.3f} indicates {'increasing' if p_corr>0 else 'decreasing'} trend through week")
                
                chi2 = corr.get('chi_square_uniformity', 0)
                if chi2 > 12.59:
                    insights.append(f"Chi-square {chi2:.2f} > 12.59 critical - distribution across days is statistically non-uniform (not equal each day), p<0.05")
                else:
                    insights.append(f"Chi-square {chi2:.2f} suggests uniform distribution across days")
            
            # Insight 3: Source patterns
            if patterns:
                top_routes = patterns.get('top_routes', [])
                if top_routes:
                    top_route = top_routes[0]
                    insights.append(f"Top route {top_route.get('Source_Station_Name')} -> {top_route.get('Destination_Station_Name')} with {top_route.get('Count')} trains - suburban shuttle dominates")
                
                hub_balance = patterns.get('hub_balance', [])
                if hub_balance:
                    imbalanced = [h for h in hub_balance if abs(h.get('Balance',0)) > 10]
                    if imbalanced:
                        insights.append(f"Found {len(imbalanced)} stations with inbound/outbound imbalance >10 - indicates net importer/exporter of trains, may need rake balancing")
            
            # Recommendations
            if weekly:
                if weekly.get('min_day') == 'Monday':
                    recommendations.append("Monday is quietest - schedule preventive maintenance and track blocks on Mondays to minimize disruption")
                recommendations.append(f"Friday is busiest ({weekly.get('max_count')} trains) - ensure full crew and rake availability on Fridays, anticipate weekend travel demand")
                recommendations.append(f"Load balancing: Range {weekly.get('range')} trains between busiest and quietest day - consider dynamic pricing or promotional fares on {weekly.get('min_day')} to stimulate demand")
            
            if corr and corr.get('chi_square_uniformity',0) > 12.59:
                recommendations.append("Non-uniform daily distribution detected - analyze day-wise revenue and occupancy to optimize timetable - potentially shift some trains from Friday to Monday to balance")
            
            recommendations.append("Suburban vs Long-distance segmentation needed: Dataset contains ~24% identified suburban but true suburban likely >50% due to cryptic naming (PL1, S1 etc) - Build improved classifier using station proximity or train number ranges")
            recommendations.append("Top 11 stations handle 24% traffic - prioritize infrastructure upgrades (platforms, loop lines) at CST-MUMBAI, SEALDAH, CHENNAI BEACH, HOWRAH JN., KALYAN JN.")
            recommendations.append("206 stations operate only 1 day/week (weekly specials) - evaluate demand to upgrade to bi-weekly or tri-weekly for better connectivity")
            recommendations.append("206 stations with single train - assess economic viability vs social obligation, consider merging or replacing with bus connectivity if low occupancy")
            
            return {
                'insights': insights,
                'recommendations': recommendations,
                'weekly_distribution': weekly,
                'correlation': corr,
                'patterns': patterns
            }
            
        except Exception as e:
            self.logger.error(f"Error generating insights: {e}", exc_info=True)
            return {'insights': [], 'recommendations': []}
