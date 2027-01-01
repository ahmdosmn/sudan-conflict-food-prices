"""
02_exploratory_analysis.py

Exploratory Data Analysis for Sudan Conflict & Food Prices.
Uses the cleaned panel dataset: panel_admin1_monthly.csv.
"""

import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns

# Set style for plots
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

# Replace the placeholder with the actual ACLED data access date before public release.
ACLED_ACCESS_DATE = '[ADD ACLED ACCESS DATE]'
ACLED_SOURCE = f'Source: ACLED, Sudan monthly Admin2 aggregates (accessed {ACLED_ACCESS_DATE}).'
WFP_SOURCE = 'Source: World Food Programme (WFP), Food Prices for Sudan via HDX.'


def add_source_note(fig, note):
    fig.subplots_adjust(bottom=0.17)
    fig.text(0.01, 0.025, note, ha='left', va='bottom', fontsize=7, color='dimgray', wrap=True)


# Create outputs directory
OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)

# Load data
df = pd.read_csv("panel_admin1_monthly.csv", parse_dates=["date"])

print("--- Data Loaded ---")
print(f"Shape: {df.shape}")

# 1. Descriptive Statistics
print("\nGenerating Descriptive Statistics...")
desc_stats = df.describe()
desc_stats.to_csv(f"{OUT_DIR}/descriptive_statistics.csv")

# 2. Missing-Price Patterns
print("Analyzing Missing Price Patterns...")
# Overall missingness
missing_pct = df.isnull().mean() * 100
missing_pct.to_csv(f"{OUT_DIR}/missing_percentages.csv")

# Missingness over time
df['has_price'] = df['staple_index_per_kg'].notnull().astype(int)
missing_over_time = df.groupby('date')['has_price'].mean()
plt.figure()
missing_over_time.plot(title='Proportion of Regions with WFP Price Data Over Time', ylabel='Proportion', xlabel='Date')
add_source_note(plt.gcf(), WFP_SOURCE)
plt.savefig(f"{OUT_DIR}/missingness_over_time.png", bbox_inches='tight', dpi=180)
plt.close()

# 3. Distributions of conflict events/fatalities and staple prices
print("Plotting Distributions...")
vars_to_plot = ['events', 'fatalities', 'sorghum_usdprice_per_kg', 'millet_usdprice_per_kg', 'staple_index_per_kg']
for var in vars_to_plot:
    plt.figure()
    # Use log scale for events and fatalities due to right-skew, add 1 to avoid log(0)
    if var in ['events', 'fatalities']:
        sns.histplot(df[var] + 1, bins=30, kde=False, log_scale=True, color='#4472C4')
        plt.title(f'Distribution of {var} (Log Scale, +1)')
        plt.xlabel(f'{var} + 1')
    else:
        sns.histplot(df[var].dropna(), bins=30, kde=True, color='#4472C4')
        plt.title(f'Distribution of {var}')
        plt.xlabel(var)
    if var in ['events', 'fatalities']:
        add_source_note(plt.gcf(), ACLED_SOURCE + ' Counts are aggregated to Admin1-month.')
    else:
        add_source_note(plt.gcf(), WFP_SOURCE + ' Prices are USD per kg; the index is a simple average of available Sorghum/Millet prices.')
    plt.savefig(f"{OUT_DIR}/dist_{var}.png", bbox_inches='tight', dpi=180)
    plt.close()

# 4. Correlations
print("Calculating Correlations...")
corr_matrix = df[['events', 'fatalities', 'sorghum_usdprice_per_kg', 'millet_usdprice_per_kg', 'staple_index_per_kg']].corr()
corr_matrix.to_csv(f"{OUT_DIR}/correlation_matrix.csv")

fig, ax = plt.subplots(figsize=(7, 5.5))
heatmap_vars = ['events', 'fatalities', 'staple_index_per_kg']
heatmap_matrix = corr_matrix.loc[heatmap_vars, heatmap_vars]
correlation_labels = ['Events', 'Fatalities', 'Staple index\n(USD/kg)']
sns.heatmap(
    heatmap_matrix,
    annot=True,
    cmap='coolwarm',
    vmin=-1,
    vmax=1,
    fmt=".2f",
    xticklabels=correlation_labels,
    yticklabels=correlation_labels,
    ax=ax
)
ax.set_title('Pooled Correlations Across Admin1-Month Observations')
ax.tick_params(axis='x', labelrotation=0)
ax.tick_params(axis='y', labelrotation=0)
fig.subplots_adjust(left=0.20, right=0.97, top=0.88, bottom=0.23)
fig.text(0.01, 0.025, ACLED_SOURCE + ' ' + WFP_SOURCE, ha='left', va='bottom', fontsize=7, color='dimgray', wrap=True)
fig.savefig(f"{OUT_DIR}/correlation_heatmap.png", bbox_inches='tight', dpi=180)
plt.close(fig)

# 5. Trends over time
print("Plotting Trends Over Time...")
# Aggregate national trends
national_trends = df.groupby('date')[['events', 'fatalities', 'staple_index_per_kg']].mean().reset_index()

fig, ax1 = plt.subplots(figsize=(12, 6))

color = 'tab:red'
ax1.set_xlabel('Date')
ax1.set_ylabel('Mean events per state-month', color=color)
ax1.plot(national_trends['date'], national_trends['events'], color=color, label='Events')
ax1.tick_params(axis='y', labelcolor=color)

ax2 = ax1.twinx()  
color = 'tab:blue'
ax2.set_ylabel('Mean observed staple index (USD/kg)', color=color)  
ax2.plot(national_trends['date'], national_trends['staple_index_per_kg'], color=color, label='Staple Index')
ax2.tick_params(axis='y', labelcolor=color)

fig.tight_layout()  
plt.title('Monthly Mean Conflict Counts and Observed Staple Prices Across States')
add_source_note(plt.gcf(), ACLED_SOURCE + ' ' + WFP_SOURCE + ' Price means use only states with observations; series are not population- or market-weighted.')
plt.savefig(f"{OUT_DIR}/trend_conflict_vs_prices.png", bbox_inches='tight', dpi=180)
plt.close()

print(f"\nEDA complete. Figures and tables saved to '{OUT_DIR}/'.")
