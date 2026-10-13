"""Tests for chronological demand prediction and future forecasting."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.data_loader import load_monthly_data
from src.data_processing import clean_monthly_data
from src.feature_engineering import add_all_features
from src.demand_prediction import (
    FORECAST_FEATURES,
    calculate_metrics,
    chronological_train_test_split,
    forecast_future_months,
)
from src.demand_prediction import get_candidate_models


def get_cleaned_data():
    cleaned, _ = clean_monthly_data(load_monthly_data())
    return cleaned


def test_chronological_split_has_12_holdout_months():
    train, test = chronological_train_test_split(get_cleaned_data())
    assert len(test) == 12
    assert test["Month"].min() > train["Month"].max()


def test_holdout_is_last_available_months():
    train, test = chronological_train_test_split(get_cleaned_data())
    assert str(test["Month"].max()) == "2026-08-01 00:00:00"


def test_metric_calculation():
    metrics = calculate_metrics([100, 200], [110, 180])
    assert abs(metrics["MAE_kWh"] - 15) < 1e-9
    assert metrics["MAPE_percent"] > 0


def test_mape_is_none_for_all_zero_actuals():
    metrics = calculate_metrics([0, 0], [1, 1])
    assert metrics["MAPE_percent"] is None


def test_candidate_models_are_distinct():
    candidates = get_candidate_models()
    assert set(candidates) == {
        "Linear Regression",
        "Random Forest",
        "Gradient Boosting",
    }


def test_future_forecast_uses_calendar_and_predicted_history():
    data = get_cleaned_data()
    train, test = chronological_train_test_split(data)
    engineered = add_all_features(train)
    complete = engineered.dropna(subset=FORECAST_FEATURES)
    model = get_candidate_models()["Linear Regression"]
    model.fit(
        complete[FORECAST_FEATURES],
        complete["Electricity_Consumption_kWh"],
    )

    forecast = forecast_future_months(data, model, horizon=3)
    assert list(forecast.columns) == ["Month", "Predicted_Consumption_kWh"]
    assert len(forecast) == 3
    assert (forecast["Predicted_Consumption_kWh"] >= 0).all()
