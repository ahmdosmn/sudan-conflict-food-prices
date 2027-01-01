# Conflict and Food Prices in Sudan: A Panel Data Analysis

*Independent research report | January 2027*

## Abstract

This project examines the association between conflict intensity and observed retail prices of Sorghum and Millet across Sudanese states. It combines ACLED monthly conflict aggregates with World Food Programme (WFP) food-price observations and constructs a balanced panel of 18 states from January 1997 through July 2026. The panel contains 6,390 state-month cells, although the constructed staple-price index is observed in 3,031 of them. Two-way fixed-effects regressions include state and year-month fixed effects, with standard errors clustered by state. In the model containing both conflict measures, `log(fatalities + 1)` is positively associated with the log staple-price index (β = 0.0253, p = 0.0059), while `log(events + 1)` is not statistically significant. However, the fatalities association is not statistically significant in every sensitivity specification. The results therefore indicate an observational association in the baseline model, not evidence that conflict caused price increases.

## 1. Research question

**How is conflict intensity associated with observed retail prices of Sorghum and Millet across Sudanese states?**

The project focuses on two conflict measures: monthly event counts and monthly fatalities. The outcome is a constructed staple-price index expressed in USD per kilogram. The analysis is designed to identify patterns in state-month data; it does not estimate household food expenditure or the causal effect of conflict on prices.

## 2. Data and construction

### Sources

- **ACLED:** The supplied file contains monthly Admin2-level aggregates with event and fatality counts. These aggregates are summed to Admin1 (state) by month. The file covers January 1997 through July 2026.
- **WFP:** The supplied WFP Food Prices for Sudan file contains market-level price observations. The analysis retains Retail Sorghum and Millet observations from January 2003 through July 2026.

The exact ACLED access date was not preserved in the project files and must be added to `ATTRIBUTION.md` before public release. The source datasets are not redistributed in the public repository.

### Panel construction

The ACLED input is already aggregated by Admin2 and month; it is not an event-by-event file. The analysis excludes 2,492 rows without an Admin2 P-code, which in the supplied file correspond to the legacy Bahr el Ghazal and Equatoria groupings. Abyei is excluded from the modern Sudan state panel. Admin1 spellings are standardized across the two sources, and event and fatality counts are summed across Admin2 units to create Admin1-month observations.

A balanced panel is then formed for 18 states over 355 months (January 1997–July 2026), yielding 6,390 state-month cells. For months with no recorded ACLED events in the retained data, event and fatality counts are set to zero.

For prices, the analysis retains WFP observations where the commodity is Sorghum or Millet and the price type is Retail. Sorghum observations are recorded in 3 kg units and Millet observations in 3.5 kg units; prices are converted to USD per kg using the WFP `usdprice` field. Prices are averaged across markets within each Admin1-month and commodity. The staple-price index is the simple average of the available Sorghum and Millet per-kg prices. If only one of the two commodities is available, that observation alone forms the index. Missing prices are not imputed.

The constructed price index is available for 3,031 of 6,390 panel cells (47.4%). Five states have fewer than 30 price observations: Al Gezira (27), Gedaref (28), Khartoum (23), Nile (22), and Sennar (27). Their available price series begin in 2023 or 2024. The index is not an official WFP index and is not weighted by market volume, population, or household consumption.

![Price observation coverage](outputs/missingness_over_time.png)

*Figure 1. Share of the 18 states with an observed constructed staple-price index in each month. Source: WFP Food Prices for Sudan via HDX.*

## 3. Empirical approach

The main specification is:

\[
\log(P_{it}) = \beta_1\log(1+E_{it}) + \beta_2\log(1+F_{it}) + \alpha_i + \lambda_t + \varepsilon_{it},
\]

where \(P_{it}\) is the constructed staple-price index for state \(i\) in month \(t\), \(E_{it}\) is the number of conflict events, and \(F_{it}\) is the number of fatalities. The model includes state fixed effects (\(\alpha_i\)) and year-month fixed effects (\(\lambda_t\)). Standard errors are clustered by state.

State fixed effects account for time-invariant differences between states. Year-month fixed effects account for shocks shared across states in a given month, including nationwide price movements and common seasonal patterns. These controls do not eliminate all time-varying confounding, measurement error, or other sources of endogeneity.

The regressions use only state-month observations with a non-missing price index (N = 3,031 in the full sample). Conflict variables use `log(x + 1)` because many state-months have zero recorded events or fatalities.

## 4. Main results

| Specification | Conflict variable | Coefficient | p-value | 95% confidence interval | N |
|---|---|---:|---:|---:|---:|
| Events only | log(events + 1) | 0.0227 | 0.100 | [-0.0044, 0.0497] | 3,031 |
| Fatalities only | log(fatalities + 1) | 0.0202 | 0.028 | [0.0022, 0.0382] | 3,031 |
| Events + fatalities | log(events + 1) | -0.0119 | 0.306 | [-0.0346, 0.0108] | 3,031 |
| Events + fatalities | log(fatalities + 1) | **0.0253** | **0.0059** | **[0.0073, 0.0433]** | 3,031 |

In the combined model, a one-unit increase in `log(fatalities + 1)` is associated with an estimated 2.6% higher staple-price index, conditional on the event measure and fixed effects. This is not the effect of one additional fatality. The coefficient on events is not statistically distinguishable from zero in the combined model.

The two log-transformed conflict measures are highly correlated (r = 0.856), which makes their separate coefficients in the combined model less stable. For context, the pooled, unadjusted correlation between raw event counts and the price index is 0.22, and between raw fatalities and the price index is 0.33. These descriptive correlations do not account for state or time effects.

![Pooled correlations](outputs/correlation_heatmap.png)

*Figure 2. Pooled correlations across Admin1-month observations. These are descriptive correlations, not fixed-effects estimates. Source: ACLED and WFP; ACLED access date to be supplied.*

## 5. Sensitivity checks

| Specification | N | Fatalities coefficient | p-value |
|---|---:|---:|---:|
| Full sample (baseline) | 3,031 | 0.0253 | 0.0059 |
| Pre-war sample (2003–2022) | 2,449 | 0.0084 | 0.0598 |
| 2023–July 2026 sample | 582 | 0.0570 | 0.0735 |
| Month-to-month price change | 2,941 | 0.0020 | 0.4765 |
| Pre-2025 sample | 2,717 | 0.0092 | 0.0262 |
| Below 99th-percentile fatalities cutoff | 2,992 | 0.0189 | 0.0064 |

The baseline association is not uniform across specifications. It is not statistically significant at the 5% level in the pre-war sample, the 2023–July 2026 sample, or the month-to-month price-change model. It remains significant in the pre-2025 sample and when observations at or above the 99th-percentile fatalities cutoff are excluded. These checks suggest that the baseline finding is sensitive to the period and outcome specification.

![Conflict and prices over time](outputs/trend_conflict_vs_prices.png)

*Figure 3. Monthly mean conflict events per state and mean observed staple-price index across states. The price series uses only states with price observations and is not population- or market-weighted. Sources: ACLED and WFP; ACLED access date to be supplied.*

## 6. Limitations and interpretation

1. **Uneven price coverage.** More than half of the 6,390 state-month cells have no observed staple-price index. Some states have very limited coverage, particularly in the later years. The regression sample is therefore not a complete representation of every state's monthly price experience.
2. **Constructed price index.** The index is an unweighted average of available Sorghum and Millet prices. Its commodity composition can change when one commodity is missing, and its market composition can change over time. It does not measure the cost of a representative household basket.
3. **Small number of clusters.** Standard errors are clustered across only 18 states. Conventional cluster-robust inference can be unreliable with a small number of clusters, so p-values should be interpreted cautiously.
4. **Collinearity.** The correlation between the log-transformed event and fatality measures is approximately 0.856. This complicates interpretation of the joint model's separate coefficients.
5. **Observational design.** Fixed effects do not eliminate state-specific time-varying confounders or establish causal direction. The analysis does not show that conflict caused price changes, nor does it estimate household-level food insecurity or affordability.
6. **Currency and data measurement.** The analysis uses the USD-price field in the WFP source file. Exchange-rate conversion, reporting gaps, and variation in market coverage may affect the measured series.

## 7. Conclusion

The baseline two-way fixed-effects model finds a positive association between conflict fatalities and the constructed staple-price index, while the event-count measure is not significant in the combined specification. However, the fatalities association weakens or becomes statistically insignificant in several sensitivity checks, and the analysis has substantial price-coverage and inference limitations. The most defensible conclusion is that the data show an association worth investigating further, not a causal estimate of conflict's effect on food prices.

## Data references

- ACLED (Armed Conflict & Event Data): https://acleddata.com/. See the [End User License Agreement](https://acleddata.com/eula), [Content Usage Terms](https://acleddata.com/contentusage), and [Attribution Policy](https://acleddata.com/attributionpolicy). Add the actual ACLED data access date before publication.
- World Food Programme, *Food Prices for Sudan*, Humanitarian Data Exchange: https://data.humdata.org/dataset/wfp-food-prices-for-sudan. Check the license attached to the specific HDX resource used.
