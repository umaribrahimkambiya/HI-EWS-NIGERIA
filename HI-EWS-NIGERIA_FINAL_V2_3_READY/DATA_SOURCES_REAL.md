# Real data sources

1. **Administrative boundaries:** geoBoundaries Nigeria ADM2, 774 features. `shapeID` is used as a stable project key when BNDA is absent.
2. **Population:** WorldPop Nigeria population v3.0 administrative package.
3. **Rainfall:** CHIRPS v2.0 daily 0.25-degree product (`days_p25.nc`) for 2018–2025, spatially aggregated to each LGA polygon.
4. **Flood impacts:** NEMA/OCHA Nigeria `Flood_affected_areas` ArcGIS layer. This source is a 2022 flood-impact layer; it is not represented as a complete 2018–2025 historical archive. The model therefore does not fabricate missing historical labels.
5. **Vulnerability:** transparent population-density proxy derived from WorldPop population and LGA geometry. It is labelled as a proxy and is not presented as measured flood exposure.

## Scientific limitation
The current real flood label source is concentrated in 2022. Therefore model metrics for later years may be unavailable or uninformative if there are no observed positives in those periods. This is preferable to fabricating labels. A future release can add a validated multi-year event-to-LGA crosswalk from DFO/other event archives.
