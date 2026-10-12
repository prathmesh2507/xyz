"""Tests for Phase 3 EDA calculations and chart functions."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.eda import (
    consumption_summary,
    correlation_matrix,
    consumption_trend_chart,
    seasonal_summary,
    yearly_summary,
)
from src.feature_engineering import add_all_features
from src.data_loader import load_monthly_data
from src.data_processing import clean_monthly_data


def get_data():
    cleaned, _ = clean_monthly_data(load_monthly_data())
    return add_all_features(cleaned)


def test_consumption_summary():
    summary = consumption_summary(get_data())
    assert 33000 < summary["minimum_kwh"] < 34000
    assert 58000 < summary["maximum_kwh"] < 59000
    assert summary["maximum_month"].startswith("2026")


def test_seasonal_summary_has_four_seasons():
    summary = seasonal_summary(get_data())
    assert set(summary["Season"]) == {
        "Winter",
        "Summer",
        "Monsoon",
        "Post-Monsoon",
    }


def test_yearly_summary_has_expected_years():
    summary = yearly_summary(get_data())
    assert set(summary["Year"]) == {2021, 2022, 2023, 2024, 2025, 2026}


def test_correlation_matrix_is_symmetric():
    correlations = correlation_matrix(get_data())
    assert correlations.shape == (7, 7)
    assert abs(correlations.to_numpy().T - correlations.to_numpy()).max() < 1e-10


def test_consumption_chart_has_required_title_and_axis():
    figure = consumption_trend_chart(get_data())
    assert figure.layout.title.text == "Monthly Electricity Consumption"
