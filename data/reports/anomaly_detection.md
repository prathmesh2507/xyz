# Phase 6 — Electricity Consumption Anomaly Detection

## Baseline Method

The primary expected-consumption baseline is the median historical consumption
for the same calendar month. This provides a more interpretable month-aware
reference than using the overall dataset median.

## Severity Thresholds

- Normal: absolute deviation below 5%.
- Low severity: absolute deviation from 5% to below 8%.
- Medium severity: absolute deviation from 8% to below 15%.
- High severity: absolute deviation of 15% or greater.

An additional forecast-residual review rule flags values when the absolute
residual is at least two standard deviations of the available residual set.

## IQR Review

An overall IQR lower and upper bound is also calculated. IQR outputs are
review aids; the alert table uses the calendar-month median baseline and
documented deviation thresholds.

## Interpretation

An anomaly means an observation differs from an explicit reference baseline.
It does not prove equipment failure, electricity theft, data error, or waste.
Recommended actions focus on verifying meter and bill records and reviewing
changes in schedules or major equipment use.
