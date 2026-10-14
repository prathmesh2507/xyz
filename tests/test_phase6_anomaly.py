"""Tests for interpretable anomaly detection."""

from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.anomaly_detection import (
    classify_alert,
    detect_anomalies,
    iqr_consumption_baseline,
)
from src.data_loader import load_monthly_data
from src.data_processing import clean_monthly_data


def get_data():
    cleaned, _ = clean_monthly_data(load_monthly_data())
    return cleaned


def test_normal_observation_is_not_flagged():
    direction, severity, recommendation = classify_alert(2.0)
    assert direction == "Normal"
    assert severity == "Normal"
    assert "No immediate review" in recommendation


def test_high_deviation_is_high_severity():
    direction, severity, _ = classify_alert(16.0)
    assert direction == "High consumption"
    assert severity == "High"


def test_low_deviation_is_low_direction():
    direction, severity, _ = classify_alert(-9.0)
    assert direction == "Low consumption"
    assert severity == "Medium"


def test_residual_rule_can_raise_high_severity():
    direction, severity, _ = classify_alert(1.0, residual_kwh=3000, residual_std_kwh=1000)
    assert direction == "High consumption"
    assert severity == "High"


def test_iqr_bounds_are_numeric_and_ordered():
    baseline = iqr_consumption_baseline(get_data())
    assert baseline["lower_bound"] < baseline["upper_bound"]
    assert baseline["expected_consumption"] > 0


def test_anomaly_table_has_required_columns():
    table = detect_anomalies(get_data())
    required = {
        "Month",
        "Electricity_Consumption_kWh",
        "Expected_Consumption_kWh",
        "Deviation_pct",
        "Alert_Type",
        "Alert_Severity",
        "Recommended_Investigation",
    }
    assert required.issubset(table.columns)
    assert len(table) == 68
