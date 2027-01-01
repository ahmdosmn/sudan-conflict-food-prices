"""
Regression Analysis for Sudan Conflict & Food Prices.

Research question:
To what extent is conflict associated with changes in staple food prices
across Sudanese regions and over time?

Uses:
    panel_admin1_monthly.csv

Key design:
- Outcome: log(staple food price)
- Main conflict measures: events and fatalities
- Region fixed effects control for time-invariant differences between regions
- Year-Month fixed effects control for nationwide changes over time AND seasonality
- Standard errors are clustered by region
- Extreme observations are retained because they represent genuine price shocks
"""

import pandas as pd
import numpy as np
import os
from linearmodels.panel import PanelOLS

# ---------------------------------------------------------
# 1. Load data
# ---------------------------------------------------------

df = pd.read_csv(
    "panel_admin1_monthly.csv",
    parse_dates=["date"]
)

print("=" * 60)
print("REGRESSION ANALYSIS")
print("=" * 60)

print(f"\nFull panel: {df.shape[0]} observations")
print(f"Regions: {df['admin1_std'].nunique()}")

# ---------------------------------------------------------
# 2. Prepare variables
# ---------------------------------------------------------

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

# We only observe prices in some region-months.
# Do not impute missing prices.
reg = df[df["staple_index_per_kg"].notna()].copy()

# Log transformation reduces the influence of the extreme
# right tail while retaining all genuine observations.
reg["log_staple_price"] = np.log(reg["staple_index_per_kg"])

# Log conflict variables + 1 because many region-months have zero conflict.
reg["log_events"] = np.log1p(reg["events"])
reg["log_fatalities"] = np.log1p(reg["fatalities"])

print(f"Price observations used: {len(reg)}")
print(f"Missing price observations excluded: {len(df) - len(reg)}")

# Configure MultiIndex for linearmodels (Entity, Time)
reg = reg.sort_values(["admin1_std", "date"])
reg = reg.set_index(["admin1_std", "date"])

# ---------------------------------------------------------
# 3. Create output directory
# ---------------------------------------------------------

OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)

# Helper function to fit PanelOLS
def fit_model(formula):
    mod = PanelOLS.from_formula(formula, data=reg, drop_absorbed=True)
    return mod.fit(cov_type="clustered", cluster_entity=True)

# ---------------------------------------------------------
# 4. Model 1: Events
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("MODEL 1: CONFLICT EVENTS")
print("=" * 60)

# TimeEffects handles both year-level macroeconomic inflation and month-level seasonality
model_events = fit_model("log_staple_price ~ log_events + EntityEffects + TimeEffects")
print(model_events.summary)

# ---------------------------------------------------------
# 5. Model 2: Fatalities
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("MODEL 2: CONFLICT FATALITIES")
print("=" * 60)

model_fatalities = fit_model("log_staple_price ~ log_fatalities + EntityEffects + TimeEffects")
print(model_fatalities.summary)

# ---------------------------------------------------------
# 6. Model 3: Events + Fatalities
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("MODEL 3: EVENTS + FATALITIES")
print("=" * 60)

model_both = fit_model("log_staple_price ~ log_events + log_fatalities + EntityEffects + TimeEffects")
print(model_both.summary)

# ---------------------------------------------------------
# 7. Save coefficient results
# ---------------------------------------------------------

results = []

models = {
    "Events only": model_events,
    "Fatalities only": model_fatalities,
    "Events + Fatalities": model_both
}

for name, model in models.items():

    for variable in ["log_events", "log_fatalities"]:
        
        # In linearmodels, model.params is a pandas Series
        if variable in model.params.index:

            results.append({
                "model": name,
                "variable": variable,
                "coefficient": model.params[variable],
                "std_error": model.std_errors[variable],
                "p_value": model.pvalues[variable],
                "confidence_lower": model.conf_int().loc[variable, "lower"],
                "confidence_upper": model.conf_int().loc[variable, "upper"],
                "r_squared": model.rsquared,
                "observations": int(model.nobs)
            })

results_df = pd.DataFrame(results)

results_df.to_csv(
    f"{OUT_DIR}/regression_results.csv",
    index=False
)

# ---------------------------------------------------------
# 8. Save model comparison
# ---------------------------------------------------------

comparison = pd.DataFrame({
    "model": list(models.keys()),
    "r_squared": [m.rsquared for m in models.values()],
    "observations": [int(m.nobs) for m in models.values()]
})

comparison.to_csv(
    f"{OUT_DIR}/model_comparison.csv",
    index=False
)

# ---------------------------------------------------------
# 9. Basic interpretation of coefficients
# ---------------------------------------------------------

print("\n" + "=" * 60)
print("KEY COEFFICIENTS")
print("=" * 60)

for name, model in models.items():

    print(f"\n{name}")

    for variable in ["log_events", "log_fatalities"]:

        if variable in model.params.index:

            coefficient = model.params[variable]
            p_value = model.pvalues[variable]

            print(
                f"{variable}: coefficient={coefficient:.4f}, "
                f"p-value={p_value:.4f}"
            )

print("\nRegression analysis complete.")
print("Results saved to outputs/regression_results.csv")
print("Model comparison saved to outputs/model_comparison.csv")
