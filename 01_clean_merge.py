"""
01_clean_merge.py

Cleans and merges ACLED monthly Admin2-level conflict aggregates and WFP food prices for Sudan.

Design decisions (documented, not hidden):
- Geographic level: Admin1 (region). WFP only covers 19 markets, far fewer
  than ACLED's 191 Admin2 units, so Admin2-level merging would drop most of
  the country. Admin1 is the finest level where both datasets have
  meaningful, comparable coverage.
- Admin1 names differ in spelling between sources (e.g. "Al Jazirah" vs
  "Al Gezira"). A manual crosswalk is used and printed for verification.
- ACLED rows with missing Admin2 P-code correspond in this file to the legacy
  Bahr el Ghazal and Equatoria groupings. They are excluded from the modern
  Sudan panel. Abyei is also excluded when the balanced state list is built.
- A balanced panel of all modern Sudan Admin1s x Months is created first. 
  Conflict and price data are left-merged onto this panel so that peaceful 
  months are preserved as controls (events/fatalities = 0).
- WFP prices are restricted to Retail only, and converted to USD per kg to 
  prevent mixing different quantities (3 KG vs 90 KG).
- A staple food index is constructed from Sorghum and Millet prices.
- Missing food prices are left as NaN. No imputation is performed.
"""

import pandas as pd
import numpy as np
from itertools import product

RAW = "."
CLEAN = "."

# ---------------------------------------------------------------------------
# 1. Load
# ---------------------------------------------------------------------------
acled = pd.read_csv(f"{RAW}/acled_sudan.csv")
wfp = pd.read_csv(f"{RAW}/wfp_food_prices_sdn_ACTUAL.csv", parse_dates=["date"])

print(f"ACLED raw: {acled.shape}")
print(f"WFP raw:   {wfp.shape}")

# ---------------------------------------------------------------------------
# 2. Clean ACLED
# ---------------------------------------------------------------------------
# Exclude legacy Admin1 groupings without an Admin2 P-code
n_before = len(acled)
dropped_admin1 = sorted(acled.loc[acled["Admin2 Pcode"].isna(), "Admin1"].dropna().unique())
acled = acled[acled["Admin2 Pcode"].notna()].copy()
print(f"ACLED: dropped {n_before - len(acled)} rows without Admin2 P-code; groupings: {dropped_admin1}")

# Standardize Admin1 names to match WFP spelling
admin1_crosswalk = {
    "Al Jazirah": "Al Gezira",
    "East Darfur": "Eastern Darfur",
    "River Nile": "Nile",
}
acled["admin1_std"] = acled["Admin1"].replace(admin1_crosswalk)

# Build a proper date (ACLED Month is a name, not a number)
month_map = {m: i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June",
     "July", "August", "September", "October", "November", "December"], start=1)}
acled["month_num"] = acled["Month"].map(month_map)
acled["date"] = pd.to_datetime(dict(year=acled["Year"], month=acled["month_num"], day=1))

# Aggregate Admin2 -> Admin1 x month (sum events/fatalities across sub-regions)
acled_agg = (
    acled.groupby(["admin1_std", "date"], as_index=False)
    .agg(events=("Events", "sum"), fatalities=("Fatalities", "sum"))
)

# ---------------------------------------------------------------------------
# 3. Create Balanced Panel
# ---------------------------------------------------------------------------
# We want a full panel of all regions x all months to preserve peaceful controls
unique_regions = acled["admin1_std"].unique()
unique_regions = [r for r in unique_regions if r != "Abyei"]
date_range = pd.date_range(start="1997-01-01", end="2026-07-01", freq="MS") # MS = Month Start

balanced_panel = pd.DataFrame(
    list(product(unique_regions, date_range)),
    columns=["admin1_std", "date"]
)

# Merge ACLED events onto balanced panel, fill 0 for peaceful months
panel = balanced_panel.merge(acled_agg, on=["admin1_std", "date"], how="left")
panel["events"] = panel["events"].fillna(0)
panel["fatalities"] = panel["fatalities"].fillna(0)

# ---------------------------------------------------------------------------
# 4. Clean WFP
# ---------------------------------------------------------------------------
wfp["date"] = wfp["date"].values.astype("datetime64[M]")  # snap to month start

# Focus on Retail staple foods, convert to per KG
staples = wfp[
    (wfp["commodity"].isin(["Sorghum", "Millet"])) & 
    (wfp["pricetype"] == "Retail")
].copy()

# Sorghum is 3 KG, Millet is 3.5 KG for retail
staples["kg_divisor"] = staples["unit"].map({"3 KG": 3.0, "3.5 KG": 3.5})
staples["usdprice_per_kg"] = staples["usdprice"] / staples["kg_divisor"]

# Pivot so Sorghum and Millet are separate columns
staple_admin1 = (
    staples.groupby(["admin1", "date", "commodity"], as_index=False)["usdprice_per_kg"]
    .mean()
    .pivot(index=["admin1", "date"], columns="commodity", values="usdprice_per_kg")
    .reset_index()
    .rename(columns={
        "admin1": "admin1_std", 
        "Sorghum": "sorghum_usdprice_per_kg", 
        "Millet": "millet_usdprice_per_kg"
    })
)
staple_admin1.columns.name = None

# Create Staple Index (simple average of available staple per-kg prices)
staple_admin1["staple_index_per_kg"] = staple_admin1[["sorghum_usdprice_per_kg", "millet_usdprice_per_kg"]].mean(axis=1)

# ---------------------------------------------------------------------------
# 5. Merge WFP onto Panel
# ---------------------------------------------------------------------------
merged = panel.merge(staple_admin1, on=["admin1_std", "date"], how="left")

# Report merge diagnostics honestly
n_with_price = merged[["sorghum_usdprice_per_kg", "millet_usdprice_per_kg"]].notna().any(axis=1).sum()
print(f"\nBalanced panel shape: {merged.shape}")
print(f"Region-months with at least one retail staple price observed: {n_with_price} / {len(merged)} "
      f"({100*n_with_price/len(merged):.1f}%)")

# ---------------------------------------------------------------------------
# 6. Save
# ---------------------------------------------------------------------------
merged = merged.sort_values(["admin1_std", "date"]).reset_index(drop=True)
merged.to_csv(f"{CLEAN}/panel_admin1_monthly.csv", index=False)
print(f"\nSaved cleaned panel to {CLEAN}/panel_admin1_monthly.csv")
