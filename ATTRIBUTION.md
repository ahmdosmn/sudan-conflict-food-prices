# Data attribution and publication checklist

## ACLED

- **Source:** ACLED (Armed Conflict & Event Data), Sudan monthly Admin2-level aggregate file.
- **Source site:** https://acleddata.com/
- **Access date:** **[ADD THE ACTUAL DATE THE FILE WAS DOWNLOADED / ACCESSED BEFORE PUBLICATION]**. This date is not recorded in the supplied project files.
- **Coverage in the supplied file:** 1997–July 2026.
- **Variables used:** Admin1, Admin2, Admin2 P-code, Month, Year, Events, Fatalities.
- **Processing:** retained rows with a non-missing Admin2 P-code; excluded the legacy Bahr el Ghazal and Equatoria groupings without P-codes; excluded Abyei from the modern Sudan panel; standardized Admin1 names; summed monthly event and fatality counts from Admin2 to Admin1; created a complete 18-state monthly panel and filled no-event months with zero.
- **Required policy review:** https://acleddata.com/eula, https://acleddata.com/contentusage, https://acleddata.com/attributionpolicy.

ACLED asks users to cite the data source, state the access date, identify the data/filters used, and explain manipulations. Its EULA permits external publication only for transformative materials that do not enable reconstruction of the underlying content. The repository therefore excludes both the source ACLED file and the derived state-month panel. All charts and report findings derived from ACLED must keep visible ACLED attribution.

## World Food Programme (WFP)

- **Source:** WFP Food Prices for Sudan, accessed through the Humanitarian Data Exchange (HDX).
- **Source page:** https://data.humdata.org/dataset/wfp-food-prices-for-sudan
- **Variables used:** date, admin1, market, commodity, unit, pricetype, usdprice.
- **Filter:** commodity = Sorghum or Millet; pricetype = Retail.
- **Processing:** convert Sorghum (3 KG) and Millet (3.5 KG) values to USD per kg; average within Admin1-month and commodity; compute the simple average of available staple prices.
- **Coverage in supplied data:** January 2003–July 2026.

The source CSV is not included in this repository. Check the license displayed on the specific HDX resource you downloaded and retain any required attribution/license notice if you later redistribute it.

## Before publishing

- [ ] Replace the ACLED access-date placeholder with the actual date.
- [ ] Check that every ACLED-derived figure includes an ACLED source note.
- [ ] Do not add `acled_sudan.csv`, `wfp_food_prices_sdn_ACTUAL.csv`, or `panel_admin1_monthly.csv` unless the relevant rights clearly permit redistribution.
- [ ] Keep the source/provider terms linked in the README.
