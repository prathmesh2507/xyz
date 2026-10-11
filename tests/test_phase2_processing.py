"""Tests for Phase 2 cleaning and feature engineering."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_loader import load_monthly_data
from src.data_processing import clean_monthly_data, detect_iqr_outliers
from src.feature_engineering import (
    add_all_features,
    get_model_feature_columns,
)


def test_cleaning_preserves_all_records():
    source = load_monthly_data()
    cleaned, log = clean_monthly_data(source)
    assert len(cleaned) == 68
    assert source.shape == (68, 13)
    assert cleaned["Month"].is_monotonic_increasing
    assert cleaned["Month"].is_unique
    assert len(log) >= 6


def test_cleaning_recalculates_calendar_fields():
    cleaned, _ = clean_monthly_data(load_monthly_data())
    assert (cleaned["Year"] == cleaned["Month"].dt.year).all()
    assert (cleaned["Month_Number"] == cleaned["Month"].dt.month).all()


def test_historical_features_do_not_use_current_target():
    cleaned, _ = clean_monthly_data(load_monthly_data())
    engineered = add_all_features(cleaned)
    first = engineered.iloc[0]
    assert first["Consumption_Lag_1"] != first["Electricity_Consumption_kWh"]
    assert engineered["Consumption_Lag_1"].isna().sum() == 1
    assert engineered["Consumption_Lag_12"].isna().sum() == 12
    assert engineered["Consumption_Rolling_3"].isna().sum() == 3
    assert engineered["Consumption_Rolling_6"].isna().sum() == 6
    assert engineered["Consumption_Rolling_12"].isna().sum() == 12


def test_lag_12_matches_prior_year_month():
    cleaned, _ = clean_monthly_data(load_monthly_data())
    engineered = add_all_features(cleaned)
    row = engineered.iloc[12]
    assert row["Consumption_Lag_12"] == engineered.iloc[0][
        "Electricity_Consumption_kWh"
    ]


def test_outlier_check_returns_without_modifying_data():
    source = load_monthly_data()
    before = source.copy()
    report = detect_iqr_outliers(source)
    assert "Electricity_Consumption_kWh" in report
    assert before.equals(source)


def test_feature_column_list_is_complete():
    features = get_model_feature_columns()
    assert "Consumption_Lag_1" in features
    assert "Month_Sin" in features
    assert "Month_Cos" in features
