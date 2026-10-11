# Phase 2 — Data Cleaning Log

The source workbook was not modified. All operations created a separate processed copy.

## Operations

1. Loaded the `Monthly Data` sheet from `data/raw/`.
2. Converted `Month` to datetime.
3. Sorted records chronologically.
4. Removed duplicate month values if found; none were found.
5. Verified and converted numeric columns.
6. Recalculated `Year` and `Month_Number` from `Month`.
7. Recalculated and validated `Season`.
8. Checked negative values.
9. Applied IQR outlier analysis for review only.
10. Did not impute missing values because the supplied dataset has zero missing cells.

## Leakage-Safe Historical Features

- Previous-month consumption: `Consumption_Lag_1`
- Same-month prior-year consumption: `Consumption_Lag_12`
- Prior 3-month rolling average: `Consumption_Rolling_3`
- Prior 6-month rolling average: `Consumption_Rolling_6`
- Prior 12-month rolling average: `Consumption_Rolling_12`

All lag and rolling features are shifted so that they use only information available before the target month.

## Calendar Features

- Month number
- Year
- Cyclic month sine
- Cyclic month cosine
