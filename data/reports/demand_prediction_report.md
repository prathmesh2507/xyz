# Phase 4 — Monthly Electricity Demand Prediction

## Validation Strategy

- Training records are ordered chronologically.
- A final 12-month period is reserved as an untouched holdout test.
- Model development uses expanding-window time-series cross-validation.
- Target values are never used to create lag or rolling features for their own month.

## Models Compared

1. Seasonal Naive Baseline
2. Linear Regression
3. Random Forest Regressor
4. Gradient Boosting Regressor

## Features

The future-safe feature set contains:

- Month number
- Year
- Cyclic month sine and cosine
- Previous-month consumption
- Previous-year-month consumption
- Shifted 3-, 6-, and 12-month rolling consumption averages

Weather fields are excluded from production forecasting features because future
weather observations would not be known when generating a real future forecast.

## Metrics

- MAE: average absolute error in kWh.
- RMSE: penalizes larger forecast errors.
- R²: explanatory performance on the evaluated sample.
- MAPE: percentage error; valid here because actual values are nonzero.

## Limitations

The dataset contains 68 monthly observations. The holdout is small and model
accuracy should be interpreted conservatively. Predictions are estimates and
are not guarantees.

## Observed Results

An execution of the Phase 4 workflow selected **Gradient Boosting** among the
three regression candidates.

- Cross-validation MAE:
  - Seasonal Naive: 1,656.06 kWh
  - Linear Regression: 5,929.40 kWh
  - Random Forest: 1,806.71 kWh
  - Gradient Boosting: 1,723.60 kWh
- Untouched holdout period: September 2025 through August 2026
- Gradient Boosting holdout MAE: 942.07 kWh
- Gradient Boosting holdout RMSE: 1,259.72 kWh
- Gradient Boosting holdout R²: 0.955
- Gradient Boosting holdout MAPE: 1.97%
- Seasonal-naive holdout MAE: 2,099.17 kWh
- Holdout residual standard deviation: 1,274.10 kWh

These results are evidence for this specific small dataset, not a guarantee of
future accuracy. The seasonal-naive model performed slightly better than the
three regression candidates on the average time-series validation MAE; Gradient
Boosting was selected for the holdout evaluation because it had the lowest
validation MAE among the configurable regression candidates.
