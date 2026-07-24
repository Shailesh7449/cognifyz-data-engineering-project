"""
Visualization Module - Level 3 & Level 4
Creates publication-quality charts with Matplotlib and Seaborn
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import List, Optional

from .config import CHARTS_DIR, DAYS_ORDER, FIGURE_DPI, COLOR_PALETTE, FIGURE_SIZE
from .utils import setup_logger

logger = setup_logger(__name__)

# Set professional style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette(COLOR_PALETTE)

# Ensure charts dir exists
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


class RailwayVisualizer:
    """Professional visualizer for railway data"""
    
    def __init__(self, dataframe: pd.DataFrame):
        self.df = dataframe.copy()
        self.logger = setup_logger(self.__class__.__name__)
    
    def _save_figure(self, fig, filename: str, dpi: int = FIGURE_DPI):
        """Save figure with professional settings"""
        try:
            path = CHARTS_DIR / filename
            fig.tight_layout()
            fig.savefig(path, dpi=dpi, bbox_inches='tight', facecolor='white')
            self.logger.info(f"Saved chart: {path}")
            plt.close(fig)
            return path
        except Exception as e:
            self.logger.error(f"Error saving figure {filename}: {e}")
            plt.close(fig)
            return None
    
    def plot_day_distribution_bar(self, save: bool = True) -> Optional[Path]:
        """Task 3.1 & 4.1: Bar plot of train distribution throughout week"""
        try:
            fig, ax = plt.subplots(figsize=FIGURE_SIZE)
            
            # Get ordered counts
            day_counts = self.df['days'].value_counts().reindex(DAYS_ORDER)
            
            # Colors: Weekday vs Weekend
            colors = ['#4C72B0' if day in ['Monday','Tuesday','Wednesday','Thursday','Friday'] else '#DD8452' 
                     for day in DAYS_ORDER]
            
            bars = ax.bar(DAYS_ORDER, [day_counts[d] for d in DAYS_ORDER], 
                         color=colors, edgecolor='black', linewidth=0.8, alpha=0.85)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 10,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=10, fontweight='bold')
            
            ax.set_title('Distribution of Train Journeys Throughout the Week\nRailway Operations Analysis', 
                        fontsize=14, fontweight='bold', pad=20)
            ax.set_xlabel('Day of Week', fontsize=12, fontweight='bold')
            ax.set_ylabel('Number of Trains', fontsize=12, fontweight='bold')
            ax.set_ylim(0, max(day_counts)*1.15)
            
            # Add legend for Weekday/Weekend
            from matplotlib.patches import Patch
            legend_elements = [
                Patch(facecolor='#4C72B0', edgecolor='black', label='Weekday (Mon-Fri)'),
                Patch(facecolor='#DD8452', edgecolor='black', label='Weekend (Sat-Sun)')
            ]
            ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
            
            # Add grid
            ax.grid(axis='y', alpha=0.3, linestyle='--')
            
            # Add annotation: Busiest and quietest
            max_day = day_counts.idxmax()
            min_day = day_counts.idxmin()
            ax.annotate(f'Busiest: {max_day}\n{day_counts.max()} trains',
                       xy=(DAYS_ORDER.index(max_day), day_counts.max()),
                       xytext=(DAYS_ORDER.index(max_day)+0.5, day_counts.max()+100),
                       arrowprops=dict(facecolor='green', shrink=0.05, width=1, headwidth=8),
                       fontsize=9, bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen", alpha=0.7))
            
            if save:
                return self._save_figure(fig, 'day_distribution.png')
            return fig
            
        except Exception as e:
            self.logger.error(f"Error plotting day distribution: {e}", exc_info=True)
            return None
    
    def plot_top_source_stations(self, top_n: int = 15, save: bool = True) -> Optional[Path]:
        """Bar chart of top source stations"""
        try:
            fig, ax = plt.subplots(figsize=(14, 7))
            
            top_sources = self.df['Source_Station_Name'].value_counts().head(top_n)
            
            # Use viridis colormap
            colors = plt.cm.viridis(np.linspace(0.1, 0.9, len(top_sources)))
            
            bars = ax.barh(range(len(top_sources)), top_sources.values, 
                          color=colors, edgecolor='black', linewidth=0.5, alpha=0.9)
            
            ax.set_yticks(range(len(top_sources)))
            ax.set_yticklabels(top_sources.index, fontsize=10)
            ax.invert_yaxis()  # Top at top
            
            # Add value labels
            for i, (station, count) in enumerate(top_sources.items()):
                ax.text(count + 5, i, f'{count}', va='center', fontsize=9, fontweight='bold')
            
            ax.set_title(f'Top {top_n} Busiest Source Stations by Number of Originating Trains\nRailway Hub Analysis', 
                        fontsize=14, fontweight='bold', pad=20)
            ax.set_xlabel('Number of Trains Originating', fontsize=12, fontweight='bold')
            ax.set_ylabel('Source Station', fontsize=12, fontweight='bold')
            
            ax.grid(axis='x', alpha=0.3, linestyle='--')
            
            if save:
                return self._save_figure(fig, f'top_{top_n}_source_stations.png')
            return fig
            
        except Exception as e:
            self.logger.error(f"Error plotting top sources: {e}", exc_info=True)
            return None
    
    def plot_top_destination_stations(self, top_n: int = 15, save: bool = True) -> Optional[Path]:
        """Bar chart of top destination stations"""
        try:
            fig, ax = plt.subplots(figsize=(14, 7))
            
            top_dest = self.df['Destination_Station_Name'].value_counts().head(top_n)
            colors = plt.cm.plasma(np.linspace(0.1, 0.9, len(top_dest)))
            
            bars = ax.barh(range(len(top_dest)), top_dest.values, 
                          color=colors, edgecolor='black', linewidth=0.5, alpha=0.9)
            
            ax.set_yticks(range(len(top_dest)))
            ax.set_yticklabels(top_dest.index, fontsize=10)
            ax.invert_yaxis()
            
            for i, count in enumerate(top_dest.values):
                ax.text(count + 5, i, f'{count}', va='center', fontsize=9, fontweight='bold')
            
            ax.set_title(f'Top {top_n} Busiest Destination Stations\nInbound Traffic Analysis', 
                        fontsize=14, fontweight='bold', pad=20)
            ax.set_xlabel('Number of Trains Terminating', fontsize=12, fontweight='bold')
            ax.set_ylabel('Destination Station', fontsize=12, fontweight='bold')
            ax.grid(axis='x', alpha=0.3, linestyle='--')
            
            if save:
                return self._save_figure(fig, f'top_{top_n}_destination_stations.png')
            return fig
            
        except Exception as e:
            self.logger.error(f"Error plotting top destinations: {e}", exc_info=True)
            return None
    
    def plot_weekday_weekend_pie(self, save: bool = True) -> Optional[Path]:
        """Pie chart for weekday vs weekend - Task 2.3 enrichment visualization"""
        try:
            # Determine if enriched data has Day_Category
            if 'Day_Category' in self.df.columns:
                day_cat_counts = self.df['Day_Category'].value_counts()
            else:
                # Calculate from days
                weekday = ['Monday','Tuesday','Wednesday','Thursday','Friday']
                weekend = ['Saturday','Sunday']
                weekday_count = self.df[self.df['days'].isin(weekday)].shape[0]
                weekend_count = self.df[self.df['days'].isin(weekend)].shape[0]
                day_cat_counts = pd.Series({'Weekday': weekday_count, 'Weekend': weekend_count})
            
            fig, ax = plt.subplots(figsize=(8, 8))
            
            colors = ['#4C72B0', '#DD8452']
            explode = (0.05, 0.05)
            
            wedges, texts, autotexts = ax.pie(day_cat_counts.values, 
                                              labels=day_cat_counts.index,
                                              autopct='%1.1f%%',
                                              startangle=90,
                                              colors=colors,
                                              explode=explode,
                                              shadow=True,
                                              textprops={'fontsize': 12, 'fontweight': 'bold'})
            
            # Enhance autopct
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(12)
            
            ax.set_title('Train Operations: Weekday vs Weekend Distribution\n71.3% Weekday Operations', 
                        fontsize=14, fontweight='bold', pad=20)
            
            # Add count annotation
            ax.text(0, -1.3, f"Weekday: {day_cat_counts.get('Weekday',0)} trains\nWeekend: {day_cat_counts.get('Weekend',0)} trains\nTotal: {len(self.df)}",
                   ha='center', fontsize=10, bbox=dict(boxstyle="round,pad=0.5", facecolor="lightgray", alpha=0.7))
            
            if save:
                return self._save_figure(fig, 'weekday_weekend_pie.png')
            return fig
            
        except Exception as e:
            self.logger.error(f"Error plotting weekday/weekend pie: {e}", exc_info=True)
            return None
    
    def plot_heatmap_source_day(self, top_n: int = 10, save: bool = True) -> Optional[Path]:
        """Heatmap of trains per source per day - Pattern analysis"""
        try:
            fig, ax = plt.subplots(figsize=(12, 8))
            
            top_sources = self.df['Source_Station_Name'].value_counts().head(top_n).index.tolist()
            df_top = self.df[self.df['Source_Station_Name'].isin(top_sources)]
            
            pivot = df_top.groupby(['Source_Station_Name', 'days']).size().unstack(fill_value=0)
            # Ensure DAYS_ORDER
            for day in DAYS_ORDER:
                if day not in pivot.columns:
                    pivot[day] = 0
            pivot = pivot[DAYS_ORDER]
            # Reorder rows by total
            pivot['Total'] = pivot.sum(axis=1)
            pivot = pivot.sort_values('Total', ascending=False).drop('Total', axis=1)
            
            sns.heatmap(pivot, annot=True, fmt='d', cmap='YlGnBu', 
                       linewidths=0.5, linecolor='gray', ax=ax,
                       cbar_kws={'label': 'Number of Trains'})
            
            ax.set_title(f'Heatmap: Train Distribution - Top {top_n} Source Stations vs Days of Week\nPattern Analysis - Color Intensity Shows Volume', 
                        fontsize=13, fontweight='bold', pad=20)
            ax.set_xlabel('Day of Week', fontsize=12, fontweight='bold')
            ax.set_ylabel('Source Station', fontsize=12, fontweight='bold')
            
            plt.xticks(rotation=45, ha='right')
            plt.yticks(rotation=0)
            
            if save:
                return self._save_figure(fig, f'heatmap_source_day_top{top_n}.png')
            return fig
            
        except Exception as e:
            self.logger.error(f"Error plotting heatmap: {e}", exc_info=True)
            return None
    
    def plot_train_type_distribution(self, save: bool = True) -> Optional[Path]:
        """Bar chart for train type enrichment - if available"""
        try:
            if 'Train_Type_Category' not in self.df.columns:
                self.logger.warning("Train_Type_Category not in dataframe, skipping")
                return None
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
            
            # Count plot
            type_counts = self.df['Train_Type_Category'].value_counts()
            colors = ['#55A868', '#4C72B0', '#C44E52']
            
            bars = ax1.bar(type_counts.index, type_counts.values, 
                          color=colors[:len(type_counts)], edgecolor='black', alpha=0.85)
            
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 20,
                        f'{int(height)}', ha='center', va='bottom', fontweight='bold')
            
            ax1.set_title('Train Type Distribution\nSuburban vs Long-Distance', fontsize=12, fontweight='bold')
            ax1.set_ylabel('Number of Trains', fontweight='bold')
            ax1.grid(axis='y', alpha=0.3)
            
            # Day Category vs Train Type stacked
            if 'Day_Category' in self.df.columns:
                cross = pd.crosstab(self.df['Train_Type_Category'], self.df['Day_Category'])
                cross.plot(kind='bar', stacked=True, ax=ax2, 
                          color=['#4C72B0', '#DD8452'], edgecolor='black', alpha=0.85)
                ax2.set_title('Train Type by Weekday/Weekend\nStacked Distribution', fontsize=12, fontweight='bold')
                ax2.set_ylabel('Count', fontweight='bold')
                ax2.legend(title='Day Category')
                ax2.grid(axis='y', alpha=0.3)
                plt.setp(ax2.get_xticklabels(), rotation=45, ha='right')
            
            fig.suptitle('Data Enrichment: Train Type Analysis', fontsize=14, fontweight='bold')
            
            if save:
                return self._save_figure(fig, 'train_type_distribution.png')
            return fig
            
        except Exception as e:
            self.logger.error(f"Error plotting train type: {e}", exc_info=True)
            return None
    
    def plot_correlation_trains_days(self, save: bool = True) -> Optional[Path]:
        """Task 3.2: Correlation between trains and days - line + bar combo"""
        try:
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
            
            # Day counts ordered
            day_counts = self.df['days'].value_counts().reindex(DAYS_ORDER)
            counts = [day_counts[d] for d in DAYS_ORDER]
            day_numbers = list(range(1, 8))
            
            # Bar + line
            bars = ax1.bar(DAYS_ORDER, counts, color='#4C72B0', alpha=0.7, edgecolor='black')
            ax1.plot(DAYS_ORDER, counts, color='red', marker='o', linewidth=2, markersize=8, label='Trend')
            
            # Mean line
            mean_count = np.mean(counts)
            ax1.axhline(y=mean_count, color='green', linestyle='--', linewidth=1.5, label=f'Mean: {mean_count:.0f}')
            
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 10,
                        f'{int(height)}', ha='center', va='bottom', fontsize=9, fontweight='bold')
            
            ax1.set_title('Trains per Day with Trend Line\nCorrelation Analysis - Daily Variation', 
                         fontsize=13, fontweight='bold')
            ax1.set_ylabel('Number of Trains', fontweight='bold')
            ax1.legend()
            ax1.grid(alpha=0.3)
            
            # Correlation scatter: Day number vs count
            ax2.scatter(day_numbers, counts, s=100, color='#DD8452', edgecolor='black', alpha=0.8, zorder=5)
            # Fit line
            z = np.polyfit(day_numbers, counts, 1)
            p = np.poly1d(z)
            ax2.plot(day_numbers, p(day_numbers), "r--", alpha=0.8, linewidth=2, 
                    label=f'Trend line: slope={z[0]:.1f}')
            
            # Annotate correlation
            corr = np.corrcoef(day_numbers, counts)[0,1]
            ax2.text(0.05, 0.95, f'Pearson r = {corr:.3f}\n{"Low correlation - no strong linear trend" if abs(corr)<0.5 else "Moderate trend"}',
                    transform=ax2.transAxes, fontsize=10,
                    bbox=dict(boxstyle="round,pad=0.5", facecolor="lightyellow", alpha=0.8),
                    verticalalignment='top')
            
            ax2.set_title('Correlation: Day Number (1=Mon,7=Sun) vs Train Count\nTask 3.2', 
                         fontsize=13, fontweight='bold')
            ax2.set_xlabel('Day Number (1=Monday ... 7=Sunday)', fontweight='bold')
            ax2.set_ylabel('Train Count', fontweight='bold')
            ax2.set_xticks(day_numbers)
            ax2.set_xticklabels([f'{i}\n{day}' for i, day in zip(day_numbers, DAYS_ORDER)])
            ax2.legend()
            ax2.grid(alpha=0.3)
            
            fig.tight_layout()
            
            if save:
                return self._save_figure(fig, 'correlation_trains_vs_days.png')
            return fig
            
        except Exception as e:
            self.logger.error(f"Error plotting correlation: {e}", exc_info=True)
            return None
    
    def generate_all_visualizations(self) -> List[Path]:
        """Generate all visualizations for Level 3 & 4"""
        try:
            self.logger.info("Generating all visualizations")
            saved_paths = []
            
            plots = [
                self.plot_day_distribution_bar(),
                self.plot_top_source_stations(top_n=15),
                self.plot_top_destination_stations(top_n=15),
                self.plot_weekday_weekend_pie(),
                self.plot_heatmap_source_day(top_n=10),
                self.plot_train_type_distribution(),
                self.plot_correlation_trains_days()
            ]
            
            for path in plots:
                if path:
                    saved_paths.append(path)
            
            self.logger.info(f"Generated {len(saved_paths)} visualizations")
            return saved_paths
            
        except Exception as e:
            self.logger.error(f"Error generating all visualizations: {e}", exc_info=True)
            return []
