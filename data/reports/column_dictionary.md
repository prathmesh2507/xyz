# Dataset Column Dictionary

## Monthly Data Sheet

| Column | Unit / Type | Meaning | Use in Project |
|---|---|---|---|
| `Month` | YYYY-MM date | Month represented by the record | Time index and chronological split |
| `Electricity_Consumption_kWh` | kWh | Monthly campus electricity consumption | Main forecasting target |
| `Average_Daily_Consumption_kWh` | kWh/day | Monthly average daily consumption | Analysis and derived-field validation |
| `Peak_Load_kW` | kW | Monthly peak-load value | Analysis only in this project |
| `Estimated_Electricity_Bill_INR` | INR | Workbook-estimated monthly electricity bill | Cost and bill trend analysis |
| `Average_Temperature_C` | degrees Celsius | Average temperature for the month | Candidate weather feature |
| `Average_Humidity_pct` | percent | Average relative humidity | Candidate weather feature |
| `Rainfall_mm` | mm | Monthly rainfall | Candidate weather feature |
| `Solar_Radiation_kWh_m2_day` | kWh/m²/day | Average daily solar radiation estimate | Solar-resource input, not generation |
| `Year` | year | Calendar year | Time feature |
| `Month_Number` | 1–12 | Calendar month number | Seasonal feature |
| `Season` | category | Winter, Summer, Monsoon, or Post-Monsoon | Seasonal analysis |
| `Weather_Data_Status` | text | Data provenance status | Prevents undocumented weather from being presented as verified observed data |

## Provenance and Interpretation Limits

- Electricity measurement provenance is not documented.
- Weather values are supplied without a documented source.
- Solar radiation is a resource variable, not actual solar generation.
- The estimated electricity bill is not necessarily an actual bill.
- Monthly peak load must not be interpreted as an hourly demand curve.
- The dataset contains 68 monthly observations and is not sufficient to promise high forecasting precision.
