"""Chronological training and forecasting for monthly electricity demand."""

from pathlib import Path
from typing import Callable

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from config import MODELS_DIR, TARGET_COLUMN
from src.feature_engineering import add_all_features


FORECAST_FEATURES = [
    "Month_Number",
    "Year",
    "Month_Sin",
    "Month_Cos",
    "Consumption_Lag_1",
    "Consumption_Lag_12",
    "Consumption_Rolling_3",
    "Consumption_Rolling_6",
    "Consumption_Rolling_12",
]


def calculate_metrics(actual, predicted) -> dict:
    """Calculate forecasting metrics in kWh, with MAPE where valid."""
    actual_array = np.asarray(actual, dtype=float)
    predicted_array = np.asarray(predicted, dtype=float)
    nonzero = actual_array != 0
    mape = (
        float(
            np.mean(
                np.abs(
                    (actual_array[nonzero] - predicted_array[nonzero])
                    / actual_array[nonzero]
                )
            )
            * 100
        )
        if nonzero.any()
        else None
    )
    return {
        "MAE_kWh": float(mean_absolute_error(actual_array, predicted_array)),
        "RMSE_kWh": float(
            np.sqrt(mean_squared_error(actual_array, predicted_array))
        ),
        "R2": float(r2_score(actual_array, predicted_array)),
        "MAPE_percent": mape,
    }


def seasonal_naive_prediction(data: pd.DataFrame) -> np.ndarray:
    """Predict each target month using the previous-year month lag."""
    if "Consumption_Lag_12" not in data.columns:
        raise ValueError("Consumption_Lag_12 is required for seasonal-naive forecasts.")
    predictions = pd.to_numeric(data["Consumption_Lag_12"], errors="coerce")
    if predictions.isna().any():
        raise ValueError("Seasonal-naive predictions require 12 months of history.")
    return predictions.to_numpy(dtype=float)


def get_candidate_models(random_state: int = 42) -> dict[str, Pipeline]:
    """Create the three regression candidate pipelines."""
    return {
        "Linear Regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", LinearRegression()),
            ]
        ),
        "Random Forest": Pipeline(
            [
                (
                    "model",
                    RandomForestRegressor(
                        n_estimators=300,
                        max_depth=5,
                        min_samples_leaf=2,
                        random_state=random_state,
                    ),
                )
            ]
        ),
        "Gradient Boosting": Pipeline(
            [
                (
                    "model",
                    GradientBoostingRegressor(
                        n_estimators=200,
                        learning_rate=0.05,
                        max_depth=2,
                        random_state=random_state,
                    ),
                )
            ]
        ),
    }


def chronological_train_test_split(
    data: pd.DataFrame,
    test_months: int = 12,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Reserve the latest complete months as an untouched holdout."""
    engineered = add_all_features(data).sort_values("Month").reset_index(drop=True)
    complete = engineered.dropna(subset=FORECAST_FEATURES).copy()
    if len(complete) <= test_months:
        raise ValueError("Not enough complete records for the requested holdout.")
    train = complete.iloc[:-test_months].copy()
    test = complete.iloc[-test_months:].copy()
    return train, test


def time_series_cross_validate(
    data: pd.DataFrame,
    n_splits: int = 4,
) -> dict:
    """Run expanding-window validation and return model/metric summaries."""
    if len(data) < n_splits + 1:
        raise ValueError("Not enough development records for time-series cross-validation.")

    splitter = TimeSeriesSplit(n_splits=n_splits)
    feature_matrix = data[FORECAST_FEATURES]
    target = data[TARGET_COLUMN]
    candidate_models = get_candidate_models()
    results = {}

    baseline_metric_folds = []
    for train_index, validation_index in splitter.split(feature_matrix):
        validation = data.iloc[validation_index]
        actual = validation[TARGET_COLUMN]
        baseline_metric_folds.append(
            calculate_metrics(
                actual,
                seasonal_naive_prediction(validation),
            )
        )

    results["Seasonal Naive"] = summarize_metric_folds(baseline_metric_folds)

    for model_name, model in candidate_models.items():
        metric_folds = []
        for train_index, validation_index in splitter.split(feature_matrix):
            training_features = feature_matrix.iloc[train_index]
            training_target = target.iloc[train_index]
            validation_features = feature_matrix.iloc[validation_index]
            validation_target = target.iloc[validation_index]
            model.fit(training_features, training_target)
            predictions = model.predict(validation_features)
            metric_folds.append(
                calculate_metrics(validation_target, predictions)
            )
        results[model_name] = summarize_metric_folds(metric_folds)

    return results


def summarize_metric_folds(metric_folds: list[dict]) -> dict:
    """Average fold metrics and expose each fold's metrics."""
    summary = {}
    for metric in ("MAE_kWh", "RMSE_kWh", "R2", "MAPE_percent"):
        values = [
            fold[metric]
            for fold in metric_folds
            if fold[metric] is not None
        ]
        summary[f"mean_{metric}"] = (
            float(np.mean(values)) if values else None
        )
    summary["fold_metrics"] = metric_folds
    return summary


def train_and_evaluate(data: pd.DataFrame) -> dict:
    """Select a model from cross-validation and evaluate it once on holdout."""
    train, test = chronological_train_test_split(data)
    cross_validation = time_series_cross_validate(train)

    candidates = [
        name
        for name in cross_validation
        if name != "Seasonal Naive"
    ]
    selected_name = min(
        candidates,
        key=lambda name: cross_validation[name]["mean_MAE_kWh"],
    )

    selected_model = get_candidate_models()[selected_name]
    selected_model.fit(
        train[FORECAST_FEATURES],
        train[TARGET_COLUMN],
    )

    holdout_predictions = selected_model.predict(test[FORECAST_FEATURES])
    holdout_metrics = calculate_metrics(
        test[TARGET_COLUMN],
        holdout_predictions,
    )
    baseline_predictions = seasonal_naive_prediction(test)
    baseline_metrics = calculate_metrics(test[TARGET_COLUMN], baseline_predictions)

    prediction_table = test[["Month", TARGET_COLUMN]].copy()
    prediction_table["Predicted_Consumption_kWh"] = holdout_predictions
    prediction_table["Baseline_Consumption_kWh"] = baseline_predictions
    prediction_table["Residual_kWh"] = (
        prediction_table[TARGET_COLUMN]
        - prediction_table["Predicted_Consumption_kWh"]
    )

    model_path = MODELS_DIR / "demand_model.pkl"
    joblib.dump(selected_model, model_path)

    residual_std = float(prediction_table["Residual_kWh"].std(ddof=1))
    return {
        "selected_model": selected_name,
        "model_path": str(model_path),
        "holdout_start": str(test["Month"].min()),
        "holdout_end": str(test["Month"].max()),
        "holdout_month_count": int(len(test)),
        "cross_validation": cross_validation,
        "holdout_metrics": holdout_metrics,
        "baseline_holdout_metrics": baseline_metrics,
        "holdout_residual_std_kWh": residual_std,
        "prediction_table": prediction_table,
    }


def forecast_future_months(
    data: pd.DataFrame,
    model,
    horizon: int = 12,
) -> pd.DataFrame:
    """Recursively forecast future monthly demand using no future actuals."""
    if horizon < 1:
        raise ValueError("Forecast horizon must be at least one month.")

    history = data.sort_values("Month").copy()
    history_values = history[TARGET_COLUMN].astype(float).tolist()
    last_month = pd.Timestamp(history["Month"].max())
    forecast_rows = []

    for step in range(1, horizon + 1):
        future_month = (last_month + pd.offsets.MonthBegin(step))
        month_number = future_month.month

        lag_1 = history_values[-1]
        lag_12 = history_values[-12] if len(history_values) >= 12 else np.nan
        rolling_3 = float(np.mean(history_values[-3:]))
        rolling_6 = float(np.mean(history_values[-6:]))
        rolling_12 = (
            float(np.mean(history_values[-12:]))
            if len(history_values) >= 12
            else float(np.mean(history_values))
        )

        row = {
            "Month": future_month,
            "Month_Number": month_number,
            "Year": future_month.year,
            "Month_Sin": np.sin(2 * np.pi * month_number / 12),
            "Month_Cos": np.cos(2 * np.pi * month_number / 12),
            "Consumption_Lag_1": lag_1,
            "Consumption_Lag_12": lag_12,
            "Consumption_Rolling_3": rolling_3,
            "Consumption_Rolling_6": rolling_6,
            "Consumption_Rolling_12": rolling_12,
        }
        if np.isnan(lag_12):
            row["Consumption_Lag_12"] = lag_1

        features = pd.DataFrame([row])[FORECAST_FEATURES]
        prediction = float(model.predict(features)[0])
        prediction = max(prediction, 0.0)
        forecast_rows.append(
            {
                "Month": future_month,
                "Predicted_Consumption_kWh": prediction,
            }
        )
        history_values.append(prediction)

    return pd.DataFrame(forecast_rows)
