# Phase 3 — Exploratory Data Analysis Findings

## Dataset and Scope

The analysis covers 68 monthly records from January 2021 through August 2026.
All charts describe historical or workbook-estimated values. They do not prove
causation or provide real-time operational measurements.

## Key Consumption Findings

- Average monthly consumption: approximately 42,948 kWh.
- Lowest recorded month: December 2021 at 33,287 kWh.
- Highest recorded month: May 2026 at 58,346 kWh.
- Average supplied daily consumption: approximately 1,412 kWh/day.

## Seasonal Findings

Consumption varies across the four documented seasons. Seasonal summaries and
bar charts should be interpreted as historical comparisons, not as proof that
season itself caused the change.

## Weather Relationships

Temperature, humidity, rainfall, and solar radiation are available for
exploration. Correlation values and trend lines are descriptive associations
only. The weather provenance is undocumented.

## Peak Load

Monthly peak load is available for trend analysis and correlation. It does not
represent an hourly demand curve and cannot identify the exact daily peak hour.

## Cost and Bill Values

The supplied bill column is estimated and has no verified tariff or utility
source. Bill trends can be displayed, but bill-per-kWh calculations must be
clearly labeled as workbook-derived estimates.

## Implications for Modeling

- Calendar month features capture annual seasonality.
- Lag and rolling features provide a simple leakage-safe monthly baseline.
- Weather variables are candidate features but have undocumented provenance.
- The small sample size requires chronological validation and conservative
  accuracy claims.
