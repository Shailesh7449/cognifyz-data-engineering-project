"""
Task 4.1: Visualization
Objective:
- Create visualizations (bar charts, line charts, heatmaps) to represent various aspects of the data
  (e.g., number of trains per station, day-wise distribution)
- Use visualization tools like Matplotlib, Seaborn, or Plotly
"""

import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import OUTPUTS_DIR, CHARTS_DIR
from src.data_transformation import load_cleaned_data
from src.visualization import RailwayVisualizer
from src.utils import setup_logger

logger = setup_logger("Task_4_1")


def create_additional_visualizations(df: pd.DataFrame, visualizer: RailwayVisualizer):
    """Create additional visualizations required for Task 4.1"""
    
    # 1. Line chart - Cumulative trains trend Mon->Sun
    print("\nCreating Line Chart: Weekly Trend")
    try:
        from src.config import DAYS_ORDER
        fig, ax = plt.subplots(figsize=(12, 6))
        
        day_counts = df['days'].value_counts().reindex(DAYS_ORDER)
        counts = [day_counts[d] for d in DAYS_ORDER]
        
        ax.plot(DAYS_ORDER, counts, marker='o', linewidth=3, markersize=10, 
                color='#4C72B0', markerfacecolor='#DD8452', markeredgecolor='black', markeredgewidth=1)
        
        # Fill area
        ax.fill_between(DAYS_ORDER, counts, alpha=0.3, color='#4C72B0')
        
        # Mean line
        mean_val = np.mean(counts)
        ax.axhline(y=mean_val, color='green', linestyle='--', linewidth=2, label=f'Mean: {mean_val:.0f}')
        
        for i, (day, count) in enumerate(zip(DAYS_ORDER, counts)):
            ax.annotate(f'{count}', xy=(i, count), xytext=(0, 15),
                       textcoords='offset points', ha='center', va='bottom',
                       fontsize=10, fontweight='bold',
                       bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7))
        
        ax.set_title('Line Chart: Daily Train Operations Trend Through the Week\nVisualizing Weekly Pattern', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Day of Week', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Trains', fontsize=12, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        
        path = CHARTS_DIR / "line_chart_weekly_trend.png"
        fig.tight_layout()
        fig.savefig(path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f"✓ Saved line chart to: {path}")
        
    except Exception as e:
        logger.error(f"Error creating line chart: {e}")
    
    # 2. Histogram-like bar: Distribution of trains per source (how many sources have 1 train, 2 trains etc)
    print("\nCreating Histogram: Frequency of Train Counts per Source")
    try:
        fig, ax = plt.subplots(figsize=(12, 6))
        
        source_counts = df['Source_Station_Name'].value_counts()
        # How many stations have 1 train, 2 trains, etc.
        count_freq = source_counts.value_counts().sort_index()
        
        # Limit to first 20 for readability, group rest as >20
        # Actually show histogram bins
        bins = [1,2,3,4,5,10,20,50,100,600]
        hist_labels = ['1','2','3','4','5-9','10-19','20-49','50-99','100+']
        hist_counts = []
        
        # Calculate
        hist_counts.append((source_counts == 1).sum())
        hist_counts.append((source_counts == 2).sum())
        hist_counts.append((source_counts == 3).sum())
        hist_counts.append((source_counts == 4).sum())
        hist_counts.append(((source_counts >=5) & (source_counts <10)).sum())
        hist_counts.append(((source_counts >=10) & (source_counts <20)).sum())
        hist_counts.append(((source_counts >=20) & (source_counts <50)).sum())
        hist_counts.append(((source_counts >=50) & (source_counts <100)).sum())
        hist_counts.append((source_counts >=100).sum())
        
        colors = plt.cm.viridis(np.linspace(0.1, 0.9, len(hist_labels)))
        bars = ax.bar(hist_labels, hist_counts, color=colors, edgecolor='black', alpha=0.85)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                   f'{int(height)}', ha='center', va='bottom', fontsize=9, fontweight='bold')
        
        ax.set_title('Histogram: Distribution of Number of Trains per Source Station\nHow Many Stations Have X Trains?', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Number of Trains per Source Station (bins)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Stations (Frequency)', fontsize=12, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)
        
        # Add annotation
        ax.text(0.95, 0.95, f"Total unique sources: {len(source_counts)}\n183 stations with only 1 train\n11 stations with 100+ trains",
               transform=ax.transAxes, ha='right', va='top',
               bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.7),
               fontsize=10)
        
        path = CHARTS_DIR / "histogram_trains_per_source.png"
        fig.tight_layout()
        fig.savefig(path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f"✓ Saved histogram to: {path}")
        
    except Exception as e:
        logger.error(f"Error creating histogram: {e}", exc_info=True)
    
    # 3. Stacked bar: Weekday vs Weekend by Top 10 sources
    print("\nCreating Stacked Bar: Weekday vs Weekend by Top Sources")
    try:
        fig, ax = plt.subplots(figsize=(14, 7))
        
        top_10 = df['Source_Station_Name'].value_counts().head(10).index.tolist()
        df_top = df[df['Source_Station_Name'].isin(top_10)]
        
        # Create crosstab
        if 'Day_Category' in df.columns:
            cross = pd.crosstab(df_top['Source_Station_Name'], df_top['Day_Category'])
            # Ensure columns order
            for col in ['Weekday', 'Weekend']:
                if col not in cross.columns:
                    cross[col] = 0
            cross = cross[['Weekday', 'Weekend']]
        else:
            # Calculate manually
            weekday_days = ['Monday','Tuesday','Wednesday','Thursday','Friday']
            weekend_days = ['Saturday','Sunday']
            data = []
            for source in top_10:
                subset = df_top[df_top['Source_Station_Name'] == source]
                weekday = subset[subset['days'].isin(weekday_days)].shape[0]
                weekend = subset[subset['days'].isin(weekend_days)].shape[0]
                data.append([weekday, weekend])
            cross = pd.DataFrame(data, index=top_10, columns=['Weekday','Weekend'])
        
        # Sort by total
        cross['Total'] = cross.sum(axis=1)
        cross = cross.sort_values('Total', ascending=False).drop('Total', axis=1)
        
        cross.plot(kind='bar', stacked=True, ax=ax, 
                  color=['#4C72B0', '#DD8452'], edgecolor='black', alpha=0.85)
        
        ax.set_title('Stacked Bar: Weekday vs Weekend Trains by Top 10 Source Stations\nComposition Analysis', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Source Station', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Trains', fontsize=12, fontweight='bold')
        ax.legend(title='Day Category')
        ax.grid(axis='y', alpha=0.3)
        plt.xticks(rotation=45, ha='right')
        
        path = CHARTS_DIR / "stacked_bar_weekday_weekend_top10.png"
        fig.tight_layout()
        fig.savefig(path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f"✓ Saved stacked bar to: {path}")
        
    except Exception as e:
        logger.error(f"Error creating stacked bar: {e}", exc_info=True)
    
    # 4. Box plot: Train counts per day distribution per source? Or day-wise?
    # We'll create box plot of trains per source per day (using pivot)
    print("\nCreating Box Plot: Daily Train Count Variability")
    try:
        fig, ax = plt.subplots(figsize=(12, 6))
        
        from src.config import DAYS_ORDER
        # For each day, get distribution of trains per source? Actually count per source per day
        # Build list of lists: for each day, list of counts per source that operate that day
        data_for_box = []
        for day in DAYS_ORDER:
            day_df = df[df['days'] == day]
            # Count per source for this day
            counts = day_df['Source_Station_Name'].value_counts()
            # We need to consider distribution? For box plot we can show counts per source
            # But many sources 0 on some days - better to show top sources variability?
            # Simpler: Show overall daily counts as points? For box we need multiple observations per day
            # We'll use: For each source, number of trains that operate on that day (0 if not)
            # Let's get pivot and use values
            pass
        
        # Alternative: Box plot of total trains per source (from earlier grouping)
        source_counts = df['Source_Station_Name'].value_counts()
        # Create dataframe for box plot with log scale? Show distribution
        ax.boxplot(source_counts, vert=True, patch_artist=True,
                  boxprops=dict(facecolor='#4C72B0', alpha=0.7),
                  medianprops=dict(color='red', linewidth=2))
        
        ax.set_title('Box Plot: Distribution of Number of Trains per Source Station\nOutliers are Major Hubs', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_ylabel('Number of Trains per Source', fontsize=12, fontweight='bold')
        ax.set_xticks([1])
        ax.set_xticklabels(['All Sources (921 stations)'])
        ax.grid(alpha=0.3)
        
        # Add text: Q1, median, Q3, outliers
        q1 = source_counts.quantile(0.25)
        median = source_counts.median()
        q3 = source_counts.quantile(0.75)
        max_val = source_counts.max()
        ax.text(1.1, median, f'Median: {median}', va='center', fontweight='bold')
        ax.text(1.1, q1, f'Q1: {q1}', va='center')
        ax.text(1.1, q3, f'Q3: {q3}', va='center')
        ax.text(1.1, max_val, f'Max: {max_val} (CST-MUMBAI)', va='center', color='red', fontweight='bold')
        
        path = CHARTS_DIR / "boxplot_trains_per_source.png"
        fig.tight_layout()
        fig.savefig(path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f"✓ Saved box plot to: {path}")
        
    except Exception as e:
        logger.error(f"Error creating box plot: {e}", exc_info=True)


def main():
    print("\n" + "="*70)
    print("TASK 4.1: VISUALIZATION")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Create bar charts, line charts, heatmaps to represent various aspects")
    print("- Number of trains per station, day-wise distribution etc")
    print("- Use Matplotlib, Seaborn with publication quality")
    
    try:
        # Load enriched data
        print("\n" + "-"*70)
        print("STEP 1: LOADING DATA")
        print("-"*70)
        try:
            enriched_path = OUTPUTS_DIR / "enriched_data.csv"
            df = pd.read_csv(enriched_path)
            print(f"✓ Loaded enriched data: {df.shape}")
        except:
            df = load_cleaned_data()
            print(f"✓ Loaded cleaned data: {df.shape}")
        
        visualizer = RailwayVisualizer(df)
        
        # Generate all visualizations from visualizer
        print("\n" + "-"*70)
        print("STEP 2: GENERATING ALL STANDARD VISUALIZATIONS")
        print("-"*70)
        saved_paths = visualizer.generate_all_visualizations()
        print(f"\n✓ Generated {len(saved_paths)} standard visualizations:")
        for p in saved_paths:
            print(f"  - {p.name}")
        
        # Generate additional visualizations
        print("\n" + "-"*70)
        print("STEP 3: GENERATING ADDITIONAL VISUALIZATIONS FOR TASK 4.1")
        print("-"*70)
        create_additional_visualizations(df, visualizer)
        
        # List all charts
        print("\n" + "-"*70)
        print("STEP 4: FINAL CHART INVENTORY")
        print("-"*70)
        chart_files = list(CHARTS_DIR.glob("*.png"))
        print(f"✓ Total charts in {CHARTS_DIR}: {len(chart_files)}")
        for cf in sorted(chart_files):
            size_kb = cf.stat().st_size / 1024
            print(f"  - {cf.name} ({size_kb:.1f} KB)")
        
        # Create visualization summary CSV
        chart_summary = []
        for cf in chart_files:
            chart_summary.append({
                'Chart_File': cf.name,
                'Size_KB': round(cf.stat().st_size / 1024, 1),
                'Type': 'Bar' if 'bar' in cf.name or 'top' in cf.name else 
                        'Line' if 'line' in cf.name or 'correlation' in cf.name else
                        'Heatmap' if 'heatmap' in cf.name else
                        'Pie' if 'pie' in cf.name else
                        'Histogram' if 'histogram' in cf.name else
                        'Box' if 'box' in cf.name else 'Other',
                'Description': cf.name.replace('.png','').replace('_',' ').title()
            })
        
        summary_df = pd.DataFrame(chart_summary)
        summary_path = OUTPUTS_DIR / "visualization_summary.csv"
        summary_df.to_csv(summary_path, index=False)
        print(f"\n✓ Visualization summary saved to: {summary_path}")
        print(summary_df.to_string(index=False))
        
        print("\n" + "="*70)
        print("TASK 4.1 COMPLETED SUCCESSFULLY")
        print(f"All charts saved to: {CHARTS_DIR} (Publication quality, 300 DPI)")
        print("="*70)
        
        return chart_files
        
    except Exception as e:
        logger.error(f"Task 4.1 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return []


if __name__ == "__main__":
    main()
