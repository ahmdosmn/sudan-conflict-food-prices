# Conflict and Food Prices in Sudan: A Panel Data Analysis

This independent research project examines whether monthly conflict intensity is associated with retail prices of two staple grains across Sudanese states.

**Research question:** How is conflict intensity associated with the observed retail prices of sorghum and millet across Sudanese states?

The analysis combines ACLED's monthly conflict aggregates with World Food Programme (WFP) food-price observations, constructs an 18-state monthly panel, and estimates two-way fixed-effects regressions. The analysis is observational: it identifies associations, not causal effects.

## Main result

In the two-way fixed-effects specification that includes both conflict measures, the coefficient on `log(fatalities + 1)` is positive and statistically significant (\(\beta = 0.0253\), p = 0.0059; 95% CI [0.0073, 0.0433]). The coefficient on `log(events + 1)` is not statistically significant (\(\beta = -0.0119\), p = 0.306).

Because the dependent variable is the log of the constructed staple-price index, the fatalities coefficient corresponds to an estimated **2.6% higher index** for a one-unit increase in `log(fatalities + 1)`, conditional on the other model terms. This is not the effect of one additional fatality, and it should not be interpreted causally.

The result is sensitive to specification and sample choice. The fatalities coefficient is not statistically significant at the 5% level in the pre-war sample, the 2023–July 2026 sample, or the month-to-month price-change model. It remains statistically significant in the pre-2025 sample and after excluding observations at or above the 99th-percentile fatalities cutoff. See the report for the full results and caveats.

## Data sources and access

The repository does **not** redistribute the source datasets or the derived panel file.

| Source | Data used | Coverage in the working files |
|---|---|---|
| [ACLED](https://acleddata.com/) | Monthly Admin2-level aggregates containing event and fatality counts; summed to Admin1 (state) by month | January 1997–July 2026 |
| [WFP Food Prices for Sudan (HDX)](https://data.humdata.org/dataset/wfp-food-prices-for-sudan) | Retail observations for Sorghum and Millet, converted to USD per kg | January 2003–July 2026 |

The ACLED file used in this project is already a monthly Admin2 aggregate, not an event-by-event file. The script then sums the counts to Admin1-month. ACLED's current terms allow external publication only of transformative outputs that do not allow the underlying data to be reverse-engineered. The source data is therefore not included. See [ACLED's EULA](https://acleddata.com/eula), [Content Usage Terms](https://acleddata.com/contentusage), and [Attribution Policy](https://acleddata.com/attributionpolicy).

The WFP source file is also omitted. Obtain it from the original HDX page and follow the license attached to that resource. The project does not grant rights to third-party data.

**Before making this repository public:** fill in the exact date on which the ACLED file was accessed in [`ATTRIBUTION.md`](ATTRIBUTION.md). That date was not preserved in the supplied project files, and ACLED asks users to record it.

## Data construction

1. Retain ACLED rows with an Admin2 P-code. The supplied file contains 2,492 rows for the legacy Bahr el Ghazal and Equatoria groupings without Admin2 P-codes; these are excluded from the present-day Sudan panel. Abyei is also excluded from the 18-state panel.
2. Standardize three Admin1 names across sources: Al Jazirah/Al Gezira, East/Eastern Darfur, and River Nile/Nile.
3. Sum ACLED event and fatality counts from Admin2 to Admin1 by month.
4. Create a balanced panel of 18 states from January 1997 through July 2026. Months without ACLED events are assigned zero events and zero fatalities.
5. Keep WFP observations for Retail Sorghum and Millet. Convert the reported 3 kg and 3.5 kg units to USD per kg.
6. Average observations across markets within each Admin1-month and commodity. Construct the staple-price index as the simple average of the available Sorghum and Millet prices. Missing prices are not imputed.

The resulting panel contains 6,390 state-month cells. The constructed staple-price index is observed in 3,031 cells (47.4%); 52.6% are missing. It is a simple constructed indicator, not an official or market-weighted food basket index.

## Method

- **Unit:** Admin1 (state) × month.
- **Outcome:** log of the constructed staple-price index in USD per kg.
- **Conflict measures:** `log(events + 1)` and `log(fatalities + 1)`.
- **Estimator:** `linearmodels.PanelOLS` with state and year-month fixed effects.
- **Standard errors:** clustered by state.
- **Price sample:** state-months with an observed staple-price index; no price imputation.

State fixed effects absorb time-invariant differences between states. Year-month fixed effects absorb shocks common across states in a given month, including nationwide price and seasonal movements. They do not remove every possible source of confounding, and they do not establish causality.

## Repository contents

The repository contains:

├── 01_clean_merge.py
├── 02_exploratory_analysis.py
├── 03_regression_analysis.py
├── 04_robustness_checks.py
├── requirements.txt
├── ATTRIBUTION.md
├── README.md
├── report.md
├── report.pdf
├── correlation_heatmap.png
├── correlation_matrix.csv
├── descriptive_statistics.csv
├── dist_events.png
├── dist_fatalities.png
├── dist_millet_usdprice_per_kg.png
├── dist_sorghum_usdprice_per_kg.png
├── dist_staple_index_per_kg.png
├── missing_percentages.csv
├── missingness_over_time.png
├── model_comparison.csv
├── regression_results.csv
├── robustness_summary.csv
└── trend_conflict_vs_prices.png

The source datasets and derived panel are excluded from the repository. The local panel is generated by 01_clean_merge.py and is not committed because it contains ACLED-derived data. Virtual environments and editor files are also excluded through .gitignore.

## Reproduce the analysis

1. Obtain the source files directly from ACLED and WFP/HDX, subject to their current access terms.
2. Place them in the project root using these exact filenames:
   - `acled_sudan.csv`
   - `wfp_food_prices_sdn_ACTUAL.csv`
3. Create an environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -r requirements.txt
   ```
4. Run the scripts in order:

   ```bash
   python 01_clean_merge.py
   python 02_exploratory_analysis.py
   python 03_regression_analysis.py
   python 04_robustness_checks.py
   ```

The scripts create the local panel and output tables/figures. The derived panel is not committed to this public repository.

## Limitations

- **Uneven price coverage:** the index is observed for 3,031 of 6,390 state-months. Five states have fewer than 30 observations: Al Gezira (27), Gedaref (28), Khartoum (23), Nile (22), and Sennar (27). Their available price series begin in 2023 or 2024.
- **Changing composition:** the index averages whichever of Sorghum and Millet is available. In some state-months it is based on one commodity only; it is not weighted by market volume or household consumption.
- **Few clusters:** standard errors are clustered across only 18 states. Conventional cluster-robust inference can be unreliable with a small number of clusters, so p-values should be treated cautiously.
- **Collinearity:** the correlation between the two log-transformed conflict measures is approximately 0.856. Their joint coefficients should therefore be interpreted cautiously.
- **Sensitivity:** the fatalities coefficient is not significant at the 5% level in all subsamples/specifications. In particular, it is not significant in the pre-war, war-period, or first-difference models.
- **No causal identification:** fixed effects do not rule out time-varying state-level confounders, measurement error, or reverse/indirect relationships.
- **USD conversion and measurement:** prices are analyzed using the USD-price field provided in the WFP file; exchange-rate conversion and market coverage may affect interpretation.

## Attribution and terms

See [`ATTRIBUTION.md`](ATTRIBUTION.md) for source attribution details and the missing ACLED access-date field. Do not upload the raw datasets or local derived panel to a public repository unless the applicable provider terms clearly permit it.
