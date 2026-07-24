"""
Task 3.1: Pattern Analysis
Objective:
- Analyze the distribution of train journeys throughout the week. Visualize using bar plots or histograms.
- Identify patterns or trends in the train operations based on source and destination stations.
"""

import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import OUTPUTS_DIR
from src.data_transformation import load_cleaned_data
from src.analysis import RailwayPatternAnalyzer
from src.visualization import RailwayVisualizer
from src.utils import setup_logger

logger = setup_logger("Task_3_1")


def main():
    print("\n" + "="*70)
    print("TASK 3.1: PATTERN ANALYSIS")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Analyze distribution of train journeys throughout the week")
    print("- Visualize results using bar plots/histograms")
    print("- Identify patterns/trends based on source and destination")
    
    try:
        # Load enriched data if available, else cleaned
        print("\n" + "-"*70)
        print("STEP 1: LOADING DATA")
        print("-"*70)
        try:
            enriched_path = OUTPUTS_DIR / "enriched_data.csv"
            df = pd.read_csv(enriched_path)
            print(f"✓ Loaded enriched data: {df.shape} from {enriched_path}")
        except:
            df = load_cleaned_data()
            print(f"✓ Loaded cleaned data: {df.shape}")
        
        analyzer = RailwayPatternAnalyzer(df)
        visualizer = RailwayVisualizer(df)
        
        # Weekly distribution analysis
        print("\n" + "-"*70)
        print("STEP 2: WEEKLY DISTRIBUTION ANALYSIS")
        print("-"*70)
        weekly_dist = analyzer.analyze_weekly_distribution()
        print("Weekly Distribution:")
        for key, value in weekly_dist.items():
            if isinstance(value, (int, float, str)):
                print(f"  {key}: {value}")
        
        print("\nOrdered Day Counts:")
        for day in ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']:
            count = weekly_dist.get('ordered_day_counts', {}).get(day, 0)
            print(f"  {day}: {count}")
        
        # Visualize weekly distribution
        print("\n" + "-"*70)
        print("STEP 3: VISUALIZING WEEKLY DISTRIBUTION")
        print("-"*70)
        day_dist_path = visualizer.plot_day_distribution_bar(save=True)
        print(f"✓ Saved day distribution chart to: {day_dist_path}")
        
        # Source-Destination patterns
        print("\n" + "-"*70)
        print("STEP 4: SOURCE & DESTINATION PATTERNS")
        print("-"*70)
        source_dest_patterns = analyzer.analyze_source_destination_patterns()
        
        print("\nTop 10 Routes (Source -> Destination):")
        for route in source_dest_patterns.get('top_routes', [])[:10]:
            print(f"  {route['Source_Station_Name']} -> {route['Destination_Station_Name']}: {route['Count']} trains")
        
        print("\nTop Bidirectional Routes (combined both ways):")
        for route_key, count in list(source_dest_patterns.get('bidirectional_top', {}).items())[:5]:
            print(f"  {route_key}: {count} total (both directions)")
        
        print("\nHub Balance (Inbound vs Outbound) - Top 10:")
        for hub in source_dest_patterns.get('hub_balance', [])[:10]:
            print(f"  {hub['Station']}: Out {hub['Outbound']}, In {hub['Inbound']}, Balance {hub['Balance']}, Total {hub['Total']}")
        
        # Additional visualizations for patterns
        print("\n" + "-"*70)
        print("STEP 5: VISUALIZING SOURCE/DESTINATION PATTERNS")
        print("-"*70)
        
        top_source_path = visualizer.plot_top_source_stations(top_n=15, save=True)
        print(f"✓ Saved top source stations chart to: {top_source_path}")
        
        top_dest_path = visualizer.plot_top_destination_stations(top_n=15, save=True)
        print(f"✓ Saved top destination chart to: {top_dest_path}")
        
        heatmap_path = visualizer.plot_heatmap_source_day(top_n=10, save=True)
        print(f"✓ Saved heatmap (source vs day) to: {heatmap_path}")
        
        # Weekday vs Weekend pattern
        print("\n" + "-"*70)
        print("STEP 6: WEEKDAY VS WEEKEND PATTERN")
        print("-"*70)
        weekday_weekend_path = visualizer.plot_weekday_weekend_pie(save=True)
        print(f"✓ Saved weekday/weekend pie to: {weekday_weekend_path}")
        
        # Train type pattern if enriched
        if 'Train_Type_Category' in df.columns:
            print("\n" + "-"*70)
            print("STEP 7: TRAIN TYPE PATTERN (from enrichment)")
            print("-"*70)
            train_type_path = visualizer.plot_train_type_distribution(save=True)
            print(f"✓ Saved train type distribution to: {train_type_path}")
        else:
            print("\nSTEP 7: Train type category not available (need enriched_data)")
        
        # Deeper pattern: Which sources peak on which days?
        print("\n" + "-"*70)
        print("STEP 8: PATTERN - PEAK DAY PER TOP SOURCE")
        print("-"*70)
        top_sources = df['Source_Station_Name'].value_counts().head(10).index.tolist()
        for source in top_sources[:5]:
            subset = df[df['Source_Station_Name'] == source]
            peak_day = subset['days'].value_counts().idxmax()
            peak_count = subset['days'].value_counts().max()
            total = len(subset)
            print(f"{source}: Peak {peak_day} ({peak_count}/{total} = {peak_count/total*100:.1f}%), Distribution: {subset['days'].value_counts().to_dict()}")
        
        # Save pattern analysis results
        print("\n" + "-"*70)
        print("STEP 9: SAVING PATTERN ANALYSIS RESULTS")
        print("-"*70)
        pattern_summary = {
            'busiest_day': weekly_dist.get('max_day'),
            'busiest_count': weekly_dist.get('max_count'),
            'quietest_day': weekly_dist.get('min_day'),
            'quietest_count': weekly_dist.get('min_count'),
            'weekday_total': weekly_dist.get('weekday_total'),
            'weekend_total': weekly_dist.get('weekend_total'),
            'trend': weekly_dist.get('trend_direction'),
            'cv_percent': weekly_dist.get('cv')
        }
        
        pattern_df = pd.DataFrame([pattern_summary])
        pattern_path = OUTPUTS_DIR / "pattern_analysis_summary.csv"
        pattern_df.to_csv(pattern_path, index=False)
        print(f"✓ Pattern summary saved to: {pattern_path}")
        
        # Save weekly distribution
        weekly_df = pd.DataFrame(list(weekly_dist.get('ordered_day_counts', {}).items()), columns=['Day', 'Train_Count'])
        weekly_path = OUTPUTS_DIR / "weekly_distribution_detailed.csv"
        weekly_df.to_csv(weekly_path, index=False)
        print(f"✓ Weekly distribution saved to: {weekly_path}")
        
        print("\n" + "="*70)
        print("TASK 3.1 COMPLETED SUCCESSFULLY")
        print("Charts saved to: outputs/charts/")
        print("="*70)
        
        return df, weekly_dist, source_dest_patterns
        
    except Exception as e:
        logger.error(f"Task 3.1 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return None, {}, {}


if __name__ == "__main__":
    main()
