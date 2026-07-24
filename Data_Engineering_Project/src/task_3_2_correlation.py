"""
Task 3.2: Correlation and Insights
Objective:
- Explore if there is any correlation between the number of trains and specific days of the week
- Provide insights and recommendations based on the analysis
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import OUTPUTS_DIR
from src.data_transformation import load_cleaned_data
from src.analysis import RailwayPatternAnalyzer
from src.visualization import RailwayVisualizer
from src.utils import setup_logger

logger = setup_logger("Task_3_2")


def main():
    print("\n" + "="*70)
    print("TASK 3.2: CORRELATION AND INSIGHTS")
    print("="*70)
    print("\nOBJECTIVE:")
    print("- Explore correlation between number of trains and specific days")
    print("- Provide insights and recommendations based on analysis")
    
    try:
        # Load data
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
        
        analyzer = RailwayPatternAnalyzer(df)
        visualizer = RailwayVisualizer(df)
        
        # Correlation analysis
        print("\n" + "-"*70)
        print("STEP 2: CORRELATION - TRAINS VS DAYS")
        print("-"*70)
        corr_results = analyzer.correlation_trains_vs_days()
        
        print("Correlation Results:")
        for key, value in corr_results.items():
            if isinstance(value, (int, float, str)):
                print(f"  {key}: {value}")
        
        print("\nDetailed Train Counts per Day (for correlation):")
        for i, (day, count) in enumerate(zip(
            ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],
            corr_results.get('train_counts_per_day', [])
        )):
            print(f"  Day {i+1} ({day}): {count} trains")
        
        print(f"\nPearson Correlation (Day Number vs Train Count): {corr_results.get('pearson_corr_day_number_vs_count', 0):.4f}")
        print(f"Spearman Correlation: {corr_results.get('spearman_corr', 0):.4f} (p={corr_results.get('spearman_p_value',0):.4f})")
        print(f"Chi-Square Uniformity Test: {corr_results.get('chi_square_uniformity',0):.2f} (critical 12.59 for uniformity, df=6)")
        print(f"Interpretation: {corr_results.get('interpretation', {})}")
        
        # Visualize correlation
        print("\n" + "-"*70)
        print("STEP 3: VISUALIZING CORRELATION")
        print("-"*70)
        corr_path = visualizer.plot_correlation_trains_days(save=True)
        print(f"✓ Saved correlation chart to: {corr_path}")
        
        # Insights and recommendations
        print("\n" + "-"*70)
        print("STEP 4: GENERATING INSIGHTS AND RECOMMENDATIONS")
        print("-"*70)
        insights_rec = analyzer.generate_insights_and_recommendations()
        
        print("\n🔍 KEY INSIGHTS:")
        for i, insight in enumerate(insights_rec.get('insights', []), 1):
            print(f"  {i}. {insight}")
        
        print("\n💡 RECOMMENDATIONS:")
        for i, rec in enumerate(insights_rec.get('recommendations', []), 1):
            print(f"  {i}. {rec}")
        
        # Additional correlation: Train Type vs Day
        print("\n" + "-"*70)
        print("STEP 5: ADDITIONAL CORRELATION - TRAIN TYPE VS WEEKDAY/WEEKEND")
        print("-"*70)
        if 'Train_Type_Category' in df.columns and 'Day_Category' in df.columns:
            cross_tab = pd.crosstab(df['Train_Type_Category'], df['Day_Category'], normalize='index') * 100
            print("Row-wise % (within each train type, % weekday vs weekend):")
            print(cross_tab.round(1).to_string())
            
            # Chi-square for train type vs day category
            try:
                from scipy.stats import chi2_contingency
                contingency = pd.crosstab(df['Train_Type_Category'], df['Day_Category'])
                chi2, p, dof, expected = chi2_contingency(contingency)
                print(f"\nChi-square test Train Type vs Day Category:")
                print(f"  Chi2 = {chi2:.2f}, p = {p:.4f}, dof = {dof}")
                if p < 0.05:
                    print(f"  Significant association (p<0.05) between train type and day category")
                else:
                    print(f"  No significant association (p>=0.05) - train type independent of weekday/weekend")
            except Exception as e:
                print(f"  Chi-square test skipped (scipy issue): {e}")
                print(f"  Contingency table:")
                print(pd.crosstab(df['Train_Type_Category'], df['Day_Category']).to_string())
        else:
            print("Enriched columns not available - skipping train type correlation")
        
        # Correlation: Source size vs day preference?
        print("\n" + "-"*70)
        print("STEP 6: CORRELATION - HUB SIZE VS WEEKEND RATIO")
        print("-"*70)
        # For each source, calculate weekend ratio and total trains, then correlate
        source_stats = []
        for source in df['Source_Station_Name'].value_counts().head(20).index:
            subset = df[df['Source_Station_Name'] == source]
            total = len(subset)
            if 'Day_Category' in df.columns:
                weekend = (subset['Day_Category'] == 'Weekend').sum()
                weekend_ratio = weekend / total if total > 0 else 0
            else:
                weekend_days = ['Saturday','Sunday']
                weekend = subset[subset['days'].isin(weekend_days)].shape[0]
                weekend_ratio = weekend / total if total > 0 else 0
            
            source_stats.append({
                'Source': source,
                'Total_Trains': total,
                'Weekend_Ratio': weekend_ratio
            })
        
        source_stats_df = pd.DataFrame(source_stats)
        if len(source_stats_df) > 1:
            corr_size_weekend = np.corrcoef(source_stats_df['Total_Trains'], source_stats_df['Weekend_Ratio'])[0,1]
            print(f"Correlation between hub size (total trains) and weekend ratio: {corr_size_weekend:.3f}")
            print("\nTop 10 hubs with weekend ratio:")
            print(source_stats_df.sort_values('Total_Trains', ascending=False).head(10).to_string(index=False))
            
            if abs(corr_size_weekend) < 0.3:
                print("\nInsight: Low correlation - big hubs don't have different weekend preference than small hubs")
            else:
                print(f"\nInsight: {'Larger hubs have higher weekend ratio' if corr_size_weekend>0 else 'Larger hubs have lower weekend ratio'}")
        
        # Save correlation results
        print("\n" + "-"*70)
        print("STEP 7: SAVING CORRELATION & INSIGHTS")
        print("-"*70)
        
        # Save correlation summary
        corr_df = pd.DataFrame([{
            'pearson_corr': corr_results.get('pearson_corr_day_number_vs_count'),
            'spearman_corr': corr_results.get('spearman_corr'),
            'chi_square_uniformity': corr_results.get('chi_square_uniformity'),
            'mean_count': corr_results.get('mean_count'),
            'std_count': corr_results.get('std_count'),
            'cv_percent': corr_results.get('cv_percent', 0)
        }])
        corr_path_csv = OUTPUTS_DIR / "correlation_analysis.csv"
        corr_df.to_csv(corr_path_csv, index=False)
        print(f"✓ Correlation analysis saved to: {corr_path_csv}")
        
        # Save insights and recommendations to text file
        insights_path = OUTPUTS_DIR / "insights_and_recommendations.txt"
        with open(insights_path, 'w') as f:
            f.write("RAILWAY DATA ANALYSIS - INSIGHTS AND RECOMMENDATIONS\n")
            f.write("="*70 + "\n\n")
            f.write("KEY INSIGHTS:\n")
            for i, insight in enumerate(insights_rec.get('insights', []), 1):
                f.write(f"{i}. {insight}\n")
            f.write("\nRECOMMENDATIONS:\n")
            for i, rec in enumerate(insights_rec.get('recommendations', []), 1):
                f.write(f"{i}. {rec}\n")
            f.write("\nCORRELATION RESULTS:\n")
            for k, v in corr_results.items():
                if isinstance(v, (int, float, str)):
                    f.write(f"{k}: {v}\n")
        
        print(f"✓ Insights and recommendations saved to: {insights_path}")
        
        print("\n" + "="*70)
        print("TASK 3.2 COMPLETED SUCCESSFULLY")
        print("="*70)
        
        return df, corr_results, insights_rec
        
    except Exception as e:
        logger.error(f"Task 3.2 failed: {e}", exc_info=True)
        print(f"\n❌ ERROR: {e}")
        return None, {}, {}


if __name__ == "__main__":
    main()
