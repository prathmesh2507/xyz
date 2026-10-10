# Phase 1 — Dataset Inspection Report

## Workbook

- File: `Green_Energy_Project_Dataset_Ready.xlsx`
- Sheets: `Monthly Data`, `Data Notes`
- Records: 68
- Coverage: January 2021 through August 2026
- Missing cells: 0
- Exact duplicate rows: 0

## Validation Summary

- `Month` is currently stored as text and will be converted to datetime in Phase 2.
- Month values are unique, valid, and continuous from January 2021 to August 2026.
- All 13 required columns are present.
- No negative numeric values were detected.
- The supplied season labels match the documented calendar-month definitions.
- The workbook and copied raw data are unchanged.

## Data Provenance

- The workbook does not identify the source of weather values.
- The workbook does not identify whether electricity values are actual, estimated, or simulated.
- Solar radiation is not campus solar generation.
- A separate provenance register is maintained rather than treating undocumented values as verified measurements.

## Known Data-Quality Considerations

- Only 68 monthly observations are available.
- Future weather is not available and must not be used in real forecasting.
- Lagged consumption features must use only prior observations.
- Costs, tariff assumptions, emission factors, solar capacity, battery capacity, and performance ratios require configurable assumptions.

## Key Statistics

| Field | Mean | Minimum | Maximum |
|---|---:|---:|---:|
| Electricity consumption | 42,948.18 kWh | 33,287 kWh | 58,346 kWh |
| Average daily consumption | 1,412.26 kWh/day | 1,073.8 kWh/day | 1,882.1 kWh/day |
| Peak load | 277.03 kW | 211.6 kW | 376.8 kW |
| Estimated bill | INR 354,322.51 | INR 274,618 | INR 481,354 |
| Temperature | 27.49 degrees Celsius | 20.1 degrees Celsius | 36.1 degrees Celsius |
| Humidity | 52.22 percent | 20 percent | 81 percent |
| Rainfall | 89.50 mm | 7.1 mm | 359.6 mm |
| Solar radiation | 5.70 kWh/m²/day | 4.19 kWh/m²/day | 6.99 kWh/m²/day |
