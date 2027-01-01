"""
04_robustness_checks.py
-----------------------
Executes sensitivity and robustness analyses for the panel regression model.
Estimates two-way fixed effects (EntityEffects and TimeEffects) across multiple
subsamples and specifications using linearmodels.PanelOLS:
  - Baseline full sample comparison
  - Pre-war subsample (2003-2022)
  - Active war subsample (2023-2026)
  - Month-to-month price change specification
  - Sample excluding recent periods (pre-2025)
  - Sample excluding observations at or above the 99th-percentile fatality cutoff
Exports summary metrics to outputs/robustness_summary.csv.
"""

import os
import pandas as pd
import numpy as np
from linearmodels.panel import PanelOLS

os.makedirs('outputs', exist_ok=True)

# 1. Load and prepare panel data
df = pd.read_csv('panel_admin1_monthly.csv')
df['date'] = pd.to_datetime(df['date'])

# Transformations
df['log_events'] = np.log1p(df['events'])
df['log_fatalities'] = np.log1p(df['fatalities'])
if 'staple_index_per_kg' in df.columns and 'log_staple_price' not in df.columns:
    df['log_staple_price'] = np.log(df['staple_index_per_kg'])

# Month-over-month price change
df = df.sort_values(['admin1_std', 'date'])
df['price_change'] = df.groupby('admin1_std')['log_staple_price'].diff()

# Set MultiIndex for linearmodels
df_panel = df.set_index(['admin1_std', 'date'])

exog_vars = ['log_events', 'log_fatalities']

def fit_panel_model(data, dep_var='log_staple_price', exog=exog_vars):
    valid_data = data.dropna(subset=[dep_var] + exog)
    model = PanelOLS(
        dependent=valid_data[dep_var],
        exog=valid_data[exog],
        entity_effects=True,
        time_effects=True
    )
    return model.fit(cov_type='clustered', cluster_entity=True), len(valid_data)

results_list = []

print("=" * 70)
print("RUNNING ROBUSTNESS CHECKS (TWO-WAY FIXED EFFECTS via PanelOLS)")
print("=" * 70)

# Check 1: Full Baseline Sample
res_full, n_full = fit_panel_model(df_panel)
results_list.append({
    'model': 'Full Sample (Baseline)',
    'n': n_full,
    'events_coef': res_full.params['log_events'],
    'events_p': res_full.pvalues['log_events'],
    'fatalities_coef': res_full.params['log_fatalities'],
    'fatalities_p': res_full.pvalues['log_fatalities'],
    'r_squared_within': res_full.rsquared_within
})

# Check 2: Pre-War Period (2003-2022)
df_prewar = df_panel.loc[(df_panel.index.get_level_values('date').year >= 2003) & 
                         (df_panel.index.get_level_values('date').year <= 2022)]
res_prewar, n_prewar = fit_panel_model(df_prewar)
results_list.append({
    'model': 'Pre-War (2003-2022)',
    'n': n_prewar,
    'events_coef': res_prewar.params['log_events'],
    'events_p': res_prewar.pvalues['log_events'],
    'fatalities_coef': res_prewar.params['log_fatalities'],
    'fatalities_p': res_prewar.pvalues['log_fatalities'],
    'r_squared_within': res_prewar.rsquared_within
})

# Check 3: Active War Period (2023-2026)
df_war = df_panel.loc[df_panel.index.get_level_values('date').year >= 2023]
res_war, n_war = fit_panel_model(df_war)
results_list.append({
    'model': 'War Period (2023–mid 2026)',
    'n': n_war,
    'events_coef': res_war.params['log_events'],
    'events_p': res_war.pvalues['log_events'],
    'fatalities_coef': res_war.params['log_fatalities'],
    'fatalities_p': res_war.pvalues['log_fatalities'],
    'r_squared_within': res_war.rsquared_within
})

# Check 4: Price Changes (First Differences)
res_diff, n_diff = fit_panel_model(df_panel, dep_var='price_change')
results_list.append({
    'model': 'Month-to-Month Price Change',
    'n': n_diff,
    'events_coef': res_diff.params['log_events'],
    'events_p': res_diff.pvalues['log_events'],
    'fatalities_coef': res_diff.params['log_fatalities'],
    'fatalities_p': res_diff.pvalues['log_fatalities'],
    'r_squared_within': res_diff.rsquared_within
})

# Check 5: Exclude 2025-2026
df_no_recent = df_panel.loc[df_panel.index.get_level_values('date').year < 2025]
res_no_recent, n_no_recent = fit_panel_model(df_no_recent)
results_list.append({
    'model': 'Pre-2025 Sample',
    'n': n_no_recent,
    'events_coef': res_no_recent.params['log_events'],
    'events_p': res_no_recent.pvalues['log_events'],
    'fatalities_coef': res_no_recent.params['log_fatalities'],
    'fatalities_p': res_no_recent.pvalues['log_fatalities'],
    'r_squared_within': res_no_recent.rsquared_within
})

# Check 6: Exclude observations at or above the 99th-percentile fatalities cutoff
cutoff = df['fatalities'].quantile(0.99)
df_trim = df_panel[df_panel['fatalities'] < cutoff]
res_trim, n_trim = fit_panel_model(df_trim)
results_list.append({
    'model': 'Below 99th Percentile Fatality Cutoff',
    'n': n_trim,
    'events_coef': res_trim.params['log_events'],
    'events_p': res_trim.pvalues['log_events'],
    'fatalities_coef': res_trim.params['log_fatalities'],
    'fatalities_p': res_trim.pvalues['log_fatalities'],
    'r_squared_within': res_trim.rsquared_within
})

# Save summary
summary_df = pd.DataFrame(results_list)
summary_df.to_csv('outputs/robustness_summary.csv', index=False)

print("\nROBUSTNESS SUMMARY:")
print(summary_df.to_string(index=False))
print("\nSaved output to outputs/robustness_summary.csv")
